import numpy as np
import pandas as pd
import logging
from src import constants, helper

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


class PokemonMatchupGenerator:
    def __init__(self):
        self.type_matrix = self._build_generation_3_type_matrix()
        self.X_out_file = "X_offline_train"
        self.y_out_file = "y_offline_train"

    def _build_generation_3_type_matrix(self) -> np.ndarray:
        num_types = len(constants.TYPE_COLS)
        matrix = np.ones((num_types, num_types))

        # --- Type Chart Multipliers (SE = 2.0, NVE = 0.5, Immune = 0.0) ---
        matrix[0, [0, 4, 14]] = 0.5  # Water
        matrix[0, [3, 6, 13]] = 2.0

        matrix[1, [1, 10]] = 0.5  # Psychic
        matrix[1, [7, 12]] = 2.0
        matrix[1, 11] = 0.0

        matrix[2, [6, 10]] = 0.5  # Normal
        matrix[2, 16] = 0.0

        matrix[3, [4, 8]] = 0.5  # Ground
        matrix[3, [6, 7, 9, 10, 13]] = 2.0
        matrix[3, 5] = 0.0

        matrix[4, [0, 3, 6]] = 2.0  # Grass
        matrix[4, [4, 5, 7, 8, 10, 13, 14]] = 0.5

        matrix[5, [6, 9, 10]] = 0.5  # Flying
        matrix[5, [8, 12, 4]] = 2.0

        matrix[6, [3, 12, 10]] = 0.5  # Rock
        matrix[6, [5, 8, 13, 15]] = 2.0

        matrix[7, [3, 6, 7, 16]] = 0.5  # Poison
        matrix[7, 4] = 2.0
        matrix[7, 10] = 0.0

        matrix[8, [1, 4, 11]] = 2.0  # Bug
        matrix[8, [5, 7, 10, 12, 13, 16]] = 0.5

        matrix[9, [0, 5]] = 2.0  # Electric
        matrix[9, [4, 9, 14]] = 0.5
        matrix[9, 3] = 0.0

        matrix[10, [6, 15]] = 2.0  # Steel
        matrix[10, [0, 9, 10, 13]] = 0.5

        matrix[11, [1, 16]] = 2.0  # Dark
        matrix[11, [11, 12]] = 0.5

        matrix[12, [2, 6, 10, 11, 15]] = 2.0  # Fighting
        matrix[12, [1, 5, 7, 8]] = 0.5
        matrix[12, 16] = 0.0

        matrix[13, [4, 8, 10, 15]] = 2.0  # Fire
        matrix[13, [0, 6, 13, 14]] = 0.5

        matrix[14, 14] = 2.0  # Dragon
        matrix[14, 10] = 0.5

        matrix[15, [3, 5, 4, 14]] = 2.0  # Ice
        matrix[15, [0, 10, 13, 15]] = 0.5

        matrix[16, [1, 16]] = 2.0  # Ghost
        matrix[16, 11] = 0.5
        matrix[16, 2] = 0.0

        return matrix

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

        X_data, y_data = [], []
        master_df.columns = master_df.columns.astype(str)

        ability_cols = [col for col in master_df.columns if col.startswith("ability_")]
        move_cols = [col for col in master_df.columns if col.startswith("move_")]

        bio_feature_cols = (
            constants.STATS_COLS + constants.TYPE_COLS + ability_cols + move_cols
        )

        all_bios = master_df[bio_feature_cols].values.astype(float)
        all_stats = master_df[constants.STATS_COLS].values.astype(float)
        all_types = master_df[constants.TYPE_COLS].values.astype(float)

        speed_index = constants.STATS_COLS.index("speed")
        attack_index = constants.STATS_COLS.index("attack")
        sp_attack_index = constants.STATS_COLS.index("sp_attack")
        defense_index = constants.STATS_COLS.index("defense")
        sp_defense_index = constants.STATS_COLS.index("sp_defense")

        log.info(
            f"Assembling {num_samples} synthetic multi-dimensional battle matchups"
        )

        for i in range(num_samples):
            idx1 = np.random.randint(0, len(master_df))
            idx2 = np.random.randint(0, len(master_df))

            p1_bio = all_bios[idx1]
            p2_bio = all_bios[idx2]

            p1_stats = all_stats[idx1]
            p1_types = all_types[idx1]
            p2_stats = all_stats[idx2]
            p2_types = all_types[idx2]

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

            speed_diff = (p1_stats[speed_index] - p2_stats[speed_index]) * 0.01

            p1_active_types = np.where(p1_types == 1)[0]
            p2_active_types = np.where(p2_types == 1)[0]

            p1_modifier = 1.0
            for t1 in p1_active_types:
                for t2 in p2_active_types:
                    p1_modifier *= self.type_matrix[t1, t2]

            p2_modifier = 1.0
            for t2 in p2_active_types:
                for t1 in p1_active_types:
                    p2_modifier *= self.type_matrix[t2, t1]

            type_edge = p1_modifier - p2_modifier

            p1_dmg = (p1_stats[attack_index] + p1_stats[sp_attack_index]) - (
                p2_stats[defense_index] + p2_stats[sp_defense_index]
            )
            p2_dmg = (p2_stats[attack_index] + p2_stats[sp_attack_index]) - (
                p1_stats[defense_index] + p1_stats[sp_defense_index]
            )
            stat_edge = (p1_dmg - p2_dmg) * 0.005

            total_raw_score = speed_diff + (type_edge * 1.5) + stat_edge
            y_advantage = 1 / (1 + np.exp(-total_raw_score))

            combined_row = np.concatenate([p1_bio, p1_asset, p2_bio, p2_asset])

            X_data.append(combined_row)
            y_data.append(y_advantage)

        X_matrix = np.array(X_data, dtype=float)
        y_matrix = np.array(y_data, dtype=float)

        np.save(f"storage/{self.X_out_file}.npy", X_matrix)
        np.save(f"storage/{self.y_out_file}.npy", y_matrix)
