import ast
import logging
from pathlib import Path

import numpy as np
import pandas as pd

from src import constants, helper

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


class PokemonMatchupGenerator:
    def __init__(self):
        self.X_out_file = "X_offline_train"
        self.y_out_file = "y_offline_train"
        self._pokemon_move_types_lookup = []

    def _get_pokemon_move_types(self, idx: int) -> list[int]:
        return self._pokemon_move_types_lookup[idx]

    def _get_interaction_vector(self, p1_types_bin, p2_types_bin):
        # 1. Extract names from the bit-vector
        type_names = [col.replace("type_", "").lower() for col in constants.TYPE_COLS]
        p1_types = [type_names[i] for i in np.where(p1_types_bin == 1)[0]]
        p2_types = [type_names[i] for i in np.where(p2_types_bin == 1)[0]]

        # 2. Offensive Vector: How effective are the 18 types against P2's defensive typing?
        # This tells the NN: "These are the weaknesses of the enemy."
        offensive_v = [
            max([constants.GEN3_ATTACK_CHART.get(t, {}).get(e, 1.0) for e in p2_types])
            for t in type_names
        ]

        # 3. Defensive Vector: How effective is P2's STAB against P1's defensive typing?
        # This tells the NN: "These are my vulnerabilities."
        # We calculate the effectiveness of P2's types against P1's types.
        defensive_v = []
        for t in type_names:
            # Does P1 have a weakness to this type?
            eff = max(
                [
                    constants.GEN3_DEFENSE_CHART.get(my_t, {}).get(t, 1.0)
                    for my_t in p1_types
                ]
            )
            defensive_v.append(eff)

        return np.concatenate([offensive_v, defensive_v])

    def generate_dataset(
        self,
        master_file: str,
        num_samples: int = 100000,
    ):
        master_df: pd.DataFrame = helper.csv_to_df(master_file)
        items_tfidf = helper.csv_to_df("items_vect")
        berries_tfidf = helper.csv_to_df("berries_vect")
        moves_features = helper.csv_to_df("moves_vect")
        moves_features.index = moves_features.index.astype(str).str.strip().str.lower()

        items_tfidf.columns = range(items_tfidf.shape[1])
        berries_tfidf.columns = range(berries_tfidf.shape[1])

        combined_assets = pd.concat([items_tfidf, berries_tfidf], axis=0)
        combined_assets.index = (
            combined_assets.index.astype(str).str.strip().str.lower()
        )

        asset_values = combined_assets.values.astype(float)
        master_df.columns = master_df.columns.astype(str)

        ability_cols = [col for col in master_df.columns if col.startswith("ability_")]
        move_cols = [col for col in master_df.columns if col.startswith("move_")]
        defense_cols = [col for col in master_df.columns if col.startswith("defense_")]
        attack_cols = [col for col in master_df.columns if col.startswith("attack_")]

        bio_feature_cols = (
            constants.TYPE_COLS + defense_cols + attack_cols + ability_cols + move_cols
        )
        all_bios = master_df[bio_feature_cols].values.astype(float)

        type_name_to_idx = {
            t_col.replace("type_", "").lower(): idx
            for idx, t_col in enumerate(constants.TYPE_COLS)
        }

        moves_df = helper.csv_to_df("moves_clean")

        self._pokemon_move_types_lookup = []
        for _, row in master_df.iterrows():
            attacks = row.get("type_attacks_list", [])
            if isinstance(attacks, str):
                try:
                    attacks = ast.literal_eval(attacks)
                except (ValueError, SyntaxError):
                    attacks = []

            move_types_for_this_pkmn = set()
            for attack_name in attacks:
                match = moves_df[
                    moves_df["name"].str.lower() == str(attack_name).lower()
                ]
                if not match.empty:
                    m_type = str(match.iloc[0]["type"]).strip().lower()
                    if m_type in type_name_to_idx:
                        move_types_for_this_pkmn.add(type_name_to_idx[m_type])

            self._pokemon_move_types_lookup.append(list(move_types_for_this_pkmn))

        log.info(
            f"Assembling {num_samples} synthetic multi-dimensional battle matchups"
        )

        X_data, y_data = [], []
        # 1. Pre-compute Base Stat Totals (assuming first 6 columns are stats)
        stats_only = (
            master_df.iloc[:, 0:6].apply(pd.to_numeric, errors="coerce").fillna(0)
        )
        bsts = stats_only.sum(axis=1)

        # 2. Define your thresholds (bottom 25% = weak, top 25% = strong)
        weak_threshold = np.percentile(bsts, 25)
        strong_threshold = np.percentile(bsts, 75)

        weak_indices = np.where(bsts < weak_threshold)[0]
        strong_indices = np.where(bsts > strong_threshold)[0]

        log.info(
            f"Pools created: {len(weak_indices)} weak, {len(strong_indices)} strong."
        )

        for i in range(num_samples):
            # 30% chance for an "Upset Scenario", 70% random
            is_upset = i < int(num_samples * 0.3)

            if is_upset and len(weak_indices) > 0 and len(strong_indices) > 0:
                # Force: Weak vs Strong
                idx1 = np.random.choice(weak_indices)
                idx2 = np.random.choice(strong_indices)
            else:
                # Random pairing
                idx1 = np.random.randint(0, len(master_df))
                idx2 = np.random.randint(0, len(master_df))

            p1_bio = all_bios[idx1]
            p2_bio = all_bios[idx2]

            p1_asset = (
                asset_values[np.random.randint(0, len(asset_values))]
                if np.random.rand() < 0.7
                else np.zeros(40)
            )
            p2_asset = (
                asset_values[np.random.randint(0, len(asset_values))]
                if np.random.rand() < 0.7
                else np.zeros(40)
            )

            num_types = len(constants.TYPE_COLS)
            p1_types = p1_bio[6 : 6 + num_types]
            p2_types = p2_bio[6 : 6 + num_types]

            type_interaction_vector = self._get_interaction_vector(p1_types, p2_types)
            # PLAYER 1: Offensive and Defensive
            p1_attack_modifier = 1.0
            p1_defense_modifier = 1.0
            p1_available_move_types = self._get_pokemon_move_types(idx1)

            if not p1_available_move_types:
                p1_available_move_types = np.where(p1_types == 1)[0].tolist()

            if p1_available_move_types:
                p1_atk_mods = []
                p1_def_mods = []
                for m_type_idx in p1_available_move_types:
                    m_type_name = (
                        constants.TYPE_COLS[m_type_idx].replace("type_", "").lower()
                    )

                    # Offensive
                    attack_col_name = f"attack_{m_type_name}"
                    if attack_col_name in bio_feature_cols:
                        atk_global_idx = bio_feature_cols.index(attack_col_name)
                        p1_atk_mods.append(p1_bio[atk_global_idx])

                    # Defensive
                    defense_col_name = f"defense_{m_type_name}"
                    if defense_col_name in bio_feature_cols:
                        def_global_idx = bio_feature_cols.index(defense_col_name)
                        p1_def_mods.append(p2_bio[def_global_idx])

                if p1_atk_mods:
                    p1_attack_modifier = max(p1_atk_mods)
                if p1_def_mods:
                    p1_defense_modifier = max(p1_def_mods)

            # PLAYER 2: Offensive and Defensive
            p2_attack_modifier = 1.0
            p2_defense_modifier = 1.0
            p2_available_move_types = self._get_pokemon_move_types(idx2)

            if not p2_available_move_types:
                p2_available_move_types = np.where(p2_types == 1)[0].tolist()

            if p2_available_move_types:
                p2_atk_mods = []
                p2_def_mods = []
                for m_type_idx in p2_available_move_types:
                    m_type_name = (
                        constants.TYPE_COLS[m_type_idx].replace("type_", "").lower()
                    )

                    # Offensive
                    attack_col_name = f"attack_{m_type_name}"
                    if attack_col_name in bio_feature_cols:
                        atk_global_idx = bio_feature_cols.index(attack_col_name)
                        p2_atk_mods.append(p2_bio[atk_global_idx])

                    # Defensive
                    defense_col_name = f"defense_{m_type_name}"
                    if defense_col_name in bio_feature_cols:
                        def_global_idx = bio_feature_cols.index(defense_col_name)
                        p2_def_mods.append(p1_bio[def_global_idx])

                if p2_atk_mods:
                    p2_attack_modifier = max(p2_atk_mods)
                if p2_def_mods:
                    p2_defense_modifier = max(p2_def_mods)

            # High defense is BAD (taking more damage) -
            # High attack is GOOD (dealing more damage) +
            p1_total_power = (p1_attack_modifier * 1.5) - (p1_defense_modifier * 1.0)
            p2_total_power = (p2_attack_modifier * 1.5) - (p2_defense_modifier * 1.0)

            type_advantage_bonus = (p1_total_power - p2_total_power) * 2.5
            total_raw_score = type_advantage_bonus

            if is_upset:
                if type_advantage_bonus > 0:
                    type_advantage_bonus += 2.0  # Force the win for the weak one

            total_raw_score = type_advantage_bonus
            y_advantage = 1 / (1 + np.exp(-total_raw_score))

            # Tips
            tip_scenario_class = 0

            # Class 1: Severe Specific Threat
            if 15 in p2_available_move_types and p1_defense_modifier > 1.5:
                tip_scenario_class = 1

            # Class 2: Walled & Vulnerable
            elif p1_attack_modifier <= 1.0 and p1_defense_modifier > 1.0:
                tip_scenario_class = 2

            # Class 3: Offensive Sweeper
            elif p1_attack_modifier > 1.5:
                tip_scenario_class = 3

            # Combine Regression and Classification
            y_multi_task_target = np.array([y_advantage, float(tip_scenario_class)])
            combined_row = np.concatenate(
                [p1_bio, p1_asset, p2_bio, p2_asset, type_interaction_vector]
            )

            X_data.append(combined_row)
            y_data.append(y_multi_task_target)

        X_matrix = np.array(X_data, dtype=float)
        y_matrix = np.array(y_data, dtype=float)

        storage_path = Path("storage")

        np.save(storage_path / f"{self.X_out_file}.npy", X_matrix)
        np.save(storage_path / f"{self.y_out_file}.npy", y_matrix)
        log.info("Generated tensors successfully saved in storage outputs.")
