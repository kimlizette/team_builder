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
        against_cols = [col for col in master_df.columns if col.startswith("against_")]
        bio_feature_cols = constants.TYPE_COLS + against_cols + ability_cols + move_cols
        all_bios = master_df[bio_feature_cols].values.astype(float)
        all_stats = master_df[constants.STATS_COLS].values.astype(float)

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

        for i in range(num_samples):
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

            p1_modifier = 1.0
            p1_available_move_types = self._get_pokemon_move_types(idx1)

            if not p1_available_move_types:
                p1_available_move_types = np.where(p1_types == 1)[0].tolist()

            if p1_available_move_types:
                p1_move_modifiers = []
                for m_type_idx in p1_available_move_types:
                    m_type_name = (
                        constants.TYPE_COLS[m_type_idx].replace("type_", "").lower()
                    )
                    against_col_name = f"against_{m_type_name}"

                    if against_col_name in bio_feature_cols:
                        against_global_idx = bio_feature_cols.index(against_col_name)
                        p1_move_modifiers.append(p2_bio[against_global_idx])
                if p1_move_modifiers:
                    p1_modifier = max(p1_move_modifiers)

            p2_modifier = 1.0
            p2_available_move_types = self._get_pokemon_move_types(idx2)

            if not p2_available_move_types:
                p2_available_move_types = np.where(p2_types == 1)[0].tolist()

            if p2_available_move_types:
                p2_move_modifiers = []
                for m_type_idx in p2_available_move_types:
                    m_type_name = (
                        constants.TYPE_COLS[m_type_idx].replace("type_", "").lower()
                    )
                    against_col_name = f"against_{m_type_name}"

                    if against_col_name in bio_feature_cols:
                        against_global_idx = bio_feature_cols.index(against_col_name)
                        p2_move_modifiers.append(p1_bio[against_global_idx])
                if p2_move_modifiers:
                    p2_modifier = max(p2_move_modifiers)

            type_advantage_bonus = (p1_modifier - p2_modifier) * 2.5
            total_raw_score = type_advantage_bonus

            y_advantage = 1 / (1 + np.exp(-total_raw_score))
            tip_scenario_class = 0

            if 15 in p2_available_move_types and p2_modifier > 1.5:
                tip_scenario_class = 1

            elif p1_modifier < 1.0 and p2_modifier > 1.0:
                tip_scenario_class = 2

            elif p1_modifier > 1.0:
                tip_scenario_class = 3

            y_multi_task_target = np.array([y_advantage, float(tip_scenario_class)])

            combined_row = np.concatenate([p1_bio, p2_bio, p1_asset, p2_asset])

            X_data.append(combined_row)
            y_data.append(y_multi_task_target)

        X_matrix = np.array(X_data, dtype=float)
        y_matrix = np.array(y_data, dtype=float)

        storage_path = Path("storage")

        np.save(storage_path / f"{self.X_out_file}.npy", X_matrix)
        np.save(storage_path / f"{self.y_out_file}.npy", y_matrix)
        log.info("Generated tensors successfully saved in storage outputs.")
