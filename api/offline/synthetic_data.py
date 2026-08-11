import ast
import logging
from pathlib import Path

import numpy as np
import pandas as pd

from src import constants, helper

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


class PokemonMatchupGenerator:
    """
    Generates synthetic Pokémon battle matchups for offline neural network training.
    """

    def __init__(self):
        """
        Initialises the generation of Pokemon battle matchs with the pokemon file name.
        """
        self.storage_dir = Path("storage")
        self.X_out_file = "X_offline_train"
        self.y_out_file = "y_offline_train"
        self._pokemon_move_types_lookup = []

    def _get_pokemon_move_types(self, idx: int) -> list[int]:
        """
        Retrieves the available move types for a specific Pokémon.

        Args:
            idx (int): pokedex ID

        Returns:
            list[int]: list of integers representing the indices of available move types.
        """
        return self._pokemon_move_types_lookup[idx]

    def _get_interaction_vector(
        self, p1_types_bin: np.ndarray, p2_types_bin: np.ndarray
    ) -> np.ndarray:
        """

        Evaluates how P1 and P2 specific types interact offensively and defensively
        against all possible types in the game. It uses Gen 3 mechanics to calculate
        damage multipliers and concatenates them into a single continuous feature
        array for the NN.

        Args:
            p1_types_bin (np.ndarray): array representing the weighting of P1 types.
            p2_types_bin (np.ndarray):  array representing the weighting of P2 types.

        Returns:
            np.ndarray: concatenated array containing the offensive and
                defensive logarithmic multiplier vectors.
        """
        type_names = [col.replace("type_", "").lower() for col in constants.TYPE_COLS]

        p1_weighted = {
            type_names[i]: val for i, val in enumerate(p1_types_bin) if val > 0
        }
        p2_weighted = {
            type_names[i]: val for i, val in enumerate(p2_types_bin) if val > 0
        }

        # Offensive Vector
        offensive_v = []
        for t in type_names:
            multiplier = 1.0
            for e_type, e_weight in p2_weighted.items():
                base_mult = constants.GEN3_ATTACK_CHART.get(t, {}).get(e_type, 1.0)
                adjusted_mult = max(0.0, 1.0 + (base_mult - 1.0) * e_weight)
                multiplier *= adjusted_mult

            offensive_v.append(multiplier)

        # Defensive Vector
        defensive_v = []
        for t in type_names:
            multiplier = 1.0
            for my_type, my_weight in p1_weighted.items():
                base_mult = constants.GEN3_DEFENCE_CHART.get(my_type, {}).get(t, 1.0)
                adjusted_mult = max(0.0, 1.0 + (base_mult - 1.0) * my_weight)
                multiplier *= adjusted_mult

            defensive_v.append(multiplier)
        return np.concatenate([offensive_v, defensive_v])

    def _prepare_feature_matrices(self, master_file: str) -> tuple:
        """
        Loads and formats all necessary CSVs into feature arrays and dataframes.

        Args:
            master_file (str): master filename

        Returns:
            tuple: feature arrays and dataframes
        """
        master_df: pd.DataFrame = helper.csv_to_df(master_file)
        master_df.columns = master_df.columns.astype(str)

        berries_tfidf = helper.csv_to_df("berries_vect")
        berries_tfidf.columns = range(berries_tfidf.shape[1])

        moves_df = helper.csv_to_df("moves_clean")

        berries_tfidf.index = berries_tfidf.index.astype(str).str.strip().str.lower()
        asset_values = berries_tfidf.select_dtypes(include=["number"]).values.astype(
            float
        )

        defence_cols = [col for col in master_df.columns if col.startswith("defence_")]
        attack_cols = [col for col in master_df.columns if col.startswith("attack_")]

        bio_feature_cols = (
            constants.STATS_COLS + constants.TYPE_COLS + defence_cols + attack_cols
        )
        all_bios = master_df[bio_feature_cols].values.astype(float)

        # Pre-compute dictionary for O(1) index lookups during the main loop
        bio_col_idx_map = {
            col_name: idx for idx, col_name in enumerate(bio_feature_cols)
        }

        return master_df, moves_df, asset_values, all_bios, bio_col_idx_map

    def _build_move_lookup(self, master_df: pd.DataFrame, moves_df: pd.DataFrame):
        """
        Parses available moves to cache the elemental type indices for each Pokemon

        Args:
            master_df (pd.DataFrame): master dataframe
            moves_df (pd.DataFrame): moves dataframe
        """
        type_name_to_idx = {
            t_col.replace("type_", "").lower(): idx
            for idx, t_col in enumerate(constants.TYPE_COLS)
        }

        self._pokemon_move_types_lookup = []
        for _, row in master_df.iterrows():
            attacks = row.get("type_attacks_list", [])
            if isinstance(attacks, str):
                try:
                    attacks = ast.literal_eval(attacks)
                except (ValueError, SyntaxError):
                    attacks = []

            move_types = set()
            for attack_name in attacks:
                match = moves_df[
                    moves_df["name"].str.lower() == str(attack_name).lower()
                ]
                if not match.empty:
                    m_type = str(match.iloc[0]["type"]).strip().lower()
                    if m_type in type_name_to_idx:
                        move_types.add(type_name_to_idx[m_type])

            self._pokemon_move_types_lookup.append(list(move_types))

    def _calculate_modifiers(
        self,
        pid: int,
        p_bio: np.ndarray,
        opp_bio: np.ndarray,
        p_types: np.ndarray,
        bio_col_pid_map: dict,
    ) -> tuple:
        """
        Calculates the max offensive and defensive modifiers for a specific player.

        Args:
            pid (int): pokedex ID to look up available move types
            p_bio (np.ndarray): array containing the player Pokemon's bios
            opp_bio (np.ndarray): array containing the opponent Pokemon's bios
            p_types (np.ndarray): array containing the types
            bio_col_pid_map (dict): mapping of feature column names to their exact
            integer indices within the biometric arrays.

        Returns:
            tuple: maximum offensive and highest defensive
        """
        attack_modifier, defence_modifier = 1.0, 1.0
        available_move_types = self._get_pokemon_move_types(pid)

        # Fallback to inherent types if no moves available
        if not available_move_types:
            available_move_types = np.where(p_types > 0)[0].tolist()

        if available_move_types:
            atk_mods, def_mods = [], []
            for m_type_idx in available_move_types:
                m_type_name = (
                    constants.TYPE_COLS[m_type_idx].replace("type_", "").lower()
                )

                atk_col = f"attack_{m_type_name}"
                if atk_col in bio_col_pid_map:
                    atk_mods.append(p_bio[bio_col_pid_map[atk_col]])

                def_col = f"defence_{m_type_name}"
                if def_col in bio_col_pid_map:
                    def_mods.append(opp_bio[bio_col_pid_map[def_col]])

            if atk_mods:
                attack_modifier = max(atk_mods)
            if def_mods:
                defence_modifier = max(def_mods)

        return attack_modifier, defence_modifier

    def generate_dataset(
        self,
        master_file: str,
        num_samples: int = 100000,
    ):
        """
        Assembles and exports a synthetic battle dataset of X features and y targets.

        Loads a master_df containing the same data in pokemon_df and the encoded types.
        Also loads vectorised items, berries, and moves.
        Iteratively randomly pairs two Pokémon, assigns them randomised item/berry
        vectors, and calculates the interaction matrix. Computes a multi-target array
        comprising a logistic win probability and a discrete categorical tip classification.
        Exports the resulting X and y matrices as NumPy (.npy) files to the storage directory.

        Args:
            master_file (str): filename of the core dataset
            num_samples (int, optional): number of synthetic 1v1 matchups to
                generate for the training dataset. Defaults to 100,000.
        """

        # Prepare Data
        master_df, moves_df, asset_values, all_bios, bio_col_idx_map = (
            self._prepare_feature_matrices(master_file)
        )

        # Lookups
        self._build_move_lookup(master_df, moves_df)

        log.info(
            f"Assembling {num_samples} synthetic multi-dimensional battle matchups"
        )
        X_data, y_data = [], []

        num_types = len(constants.TYPE_COLS)
        asset_feature_length = asset_values.shape[1]
        num_pokemon = len(master_df)
        num_assets = len(asset_values)

        # Generate Samples
        for _ in range(num_samples):
            pid1, pid2 = np.random.randint(0, num_pokemon, size=2)
            p1_bio, p2_bio = all_bios[pid1], all_bios[pid2]

            # Assign random assets (70% chance for empty zeros)
            p1_asset = (
                asset_values[np.random.randint(0, num_assets)]
                if np.random.rand() < 0.3
                else np.zeros(asset_feature_length)
            )
            p2_asset = (
                asset_values[np.random.randint(0, num_assets)]
                if np.random.rand() < 0.3
                else np.zeros(asset_feature_length)
            )

            p1_types, p2_types = p1_bio[6 : 6 + num_types], p2_bio[6 : 6 + num_types]
            type_interaction_vector = self._get_interaction_vector(p1_types, p2_types)

            # Extract Modifiers
            p1_atk_mod, p1_def_mod = self._calculate_modifiers(
                pid1, p1_bio, p2_bio, p1_types, bio_col_idx_map
            )
            p2_atk_mod, p2_def_mod = self._calculate_modifiers(
                pid2, p2_bio, p1_bio, p2_types, bio_col_idx_map
            )

            # Isolate the type interactions for evaluation
            offensive_interactions = type_interaction_vector[:num_types]
            defensive_interactions = type_interaction_vector[num_types:]

            p1_active_multipliers = offensive_interactions * p1_types
            p2_active_multipliers = defensive_interactions * p2_types

            # Extract the max multiplier only for the types they actually have
            max_offensive_multiplier = (
                max(p1_active_multipliers) if sum(p1_types) > 0 else 1.0
            )
            max_defensive_multiplier = (
                max(p2_active_multipliers) if sum(p2_types) > 0 else 1.0
            )

            # Compute Advantage Score
            p1_total_power = (p1_atk_mod * max_offensive_multiplier * 2.5) - (
                p1_def_mod * 0.8
            )
            p2_total_power = (p2_atk_mod * max_defensive_multiplier * 2.5) - (
                p2_def_mod * 0.8
            )

            y_advantage = 1 / (1 + np.exp(-((p1_total_power - p2_total_power) * 1)))

            # Evaluate Tip Classification Target
            tip_scenario_class = 0

            # Prioritise Massive Type Advantages (Offensive Sweeper)
            if max_offensive_multiplier >= 2.0:
                tip_scenario_class = 2

            # Penalise Severe Type Disadvantages combined with weak biometrics (Walled)
            elif max_defensive_multiplier >= 2.0 and p1_atk_mod <= 1.0:
                tip_scenario_class = 1

            # Fallback to raw biometric evaluation for neutral type matchups
            elif p1_atk_mod <= 1.0 and p1_def_mod > 1.0:
                tip_scenario_class = 1
            elif p1_atk_mod > 1.5:
                tip_scenario_class = 2

            # Assemble and Append
            X_data.append(
                np.concatenate(
                    [p1_bio, p1_asset, p2_bio, p2_asset, type_interaction_vector]
                )
            )
            y_data.append(np.array([y_advantage, float(tip_scenario_class)]))

        # Save Outputs
        X_matrix = np.array(X_data, dtype=float)
        y_matrix = np.array(y_data, dtype=float)

        self.storage_dir.mkdir(exist_ok=True)
        np.save(self.storage_dir / f"{self.X_out_file}.npy", X_matrix)
        np.save(self.storage_dir / f"{self.y_out_file}.npy", y_matrix)
        log.info("Generated tensors successfully saved in storage outputs")
        log.info("Synthetic Data Dimensions")
        log.info(
            f"X_matrix shape: {X_matrix.shape}  # [P1_bio, P1_asset, P2_bio, P2_asset, Type_Interaction]"
        )
        log.info(
            f"y_matrix shape: {y_matrix.shape}    # [Win_Probability, Tip_Classification]\n"
        )

        log.info("Sample Matchup Target Output (First Row)")
        log.info(f"Win Probability Score: {y_matrix[0, 0]:.4f}")
        log.info(f"Tip Scenario Class: {int(y_matrix[0, 1])}")
