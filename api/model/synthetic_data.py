import numpy as np
import pandas as pd
from pathlib import Path


def generate_universal_matchups(stats_and_types_path: Path, num_samples: int = 100000):
    master_df = pd.read_csv(stats_and_types_path)

    stat_cols = ["hp", "attack", "defense", "sp_attack", "sp_defense", "speed"]
    type_cols = [
        "water",
        "psychic",
        "normal",
        "ground",
        "grass",
        "flying",
        "rock",
        "poison",
        "bug",
        "electric",
        "steel",
        "dark",
        "fighting",
        "fire",
        "dragon",
        "ice",
        "ghost",
    ]

    num_types = len(type_cols)
    type_matrix = np.ones((num_types, num_types))

    # SE = Super Effective | NVE = Not Very Effective
    # --- Water attacks (Row 0) ---
    type_matrix[0, [0, 4, 14]] = 0.5  # NVE vs Water, Grass, Dragon
    type_matrix[0, [3, 6, 13]] = 2.0  # SE vs Ground, Rock, Fire

    # --- Psychic attacks (Row 1) ---
    type_matrix[1, [1, 10]] = 0.5  # NVE vs Psychic, Steel
    type_matrix[1, [7, 12]] = 2.0  # SE vs Poison, Fighting
    type_matrix[1, 11] = 0.0  # Immune: Dark blocks Psychic entirely

    # --- Normal attacks (Row 2) ---
    type_matrix[2, [6, 10]] = 0.5  # NVE vs Rock, Steel
    type_matrix[2, 16] = 0.0  # Immune: Ghost blocks Normal entirely

    # --- Ground attacks (Row 3) ---
    type_matrix[3, [4, 8]] = 0.5  # NVE vs Grass, Bug
    type_matrix[3, [6, 7, 9, 10, 13]] = 2.0  # SE vs Rock, Poison, Electric, Steel, Fire
    type_matrix[3, 5] = 0.0  # Immune: Flying blocks Ground entirely

    # --- Grass attacks (Row 4) ---
    type_matrix[4, [0, 3, 6]] = 2.0  # SE vs Water, Ground, Rock
    type_matrix[4, [4, 5, 7, 8, 10, 13, 14]] = (
        0.5  # NVE vs Grass, Flying, Poison, Bug, Steel, Fire, Dragon
    )

    # --- Flying attacks (Row 5) ---
    type_matrix[5, [6, 9, 10]] = 0.5  # NVE vs Rock, Electric, Steel
    type_matrix[5, [8, 12, 4]] = 2.0  # SE vs Bug, Fighting, Grass

    # --- Rock attacks (Row 6) ---
    type_matrix[6, [3, 12, 10]] = 0.5  # NVE vs Ground, Fighting, Steel
    type_matrix[6, [5, 8, 13, 15]] = 2.0  # SE vs Flying, Bug, Fire, Ice

    # --- Poison attacks (Row 7) ---
    type_matrix[7, [3, 6, 7, 16]] = 0.5  # NVE vs Ground, Rock, Poison, Ghost
    type_matrix[7, 4] = 2.0  # SE vs Grass
    type_matrix[7, 10] = 0.0  # Immune: Steel blocks Poison entirely

    # --- Bug attacks (Row 8) ---
    type_matrix[8, [1, 4, 11]] = 2.0  # SE vs Psychic, Grass, Dark
    type_matrix[8, [5, 7, 10, 12, 13, 16]] = (
        0.5  # NVE vs Flying, Poison, Steel, Fighting, Fire, Ghost
    )

    # --- Electric attacks (Row 9) ---
    type_matrix[9, [0, 5]] = 2.0  # SE vs Water, Flying
    type_matrix[9, [4, 9, 14]] = 0.5  # NVE vs Grass, Electric, Dragon
    type_matrix[9, 3] = 0.0  # Immune: Ground blocks Electric entirely

    # --- Steel attacks (Row 10) ---
    type_matrix[10, [6, 15]] = 2.0  # SE vs Rock, Ice
    type_matrix[10, [0, 9, 10, 13]] = 0.5  # NVE vs Water, Electric, Steel, Fire

    # --- Dark attacks (Row 11) ---
    type_matrix[11, [1, 16]] = 2.0  # SE vs Psychic, Ghost
    type_matrix[11, [11, 12]] = 0.5  # NVE vs Dark, Fighting

    # --- Fighting attacks (Row 12) ---
    type_matrix[12, [2, 6, 10, 11, 15]] = 2.0  # SE vs Normal, Rock, Steel, Dark, Ice
    type_matrix[12, [1, 5, 7, 8]] = 0.5  # NVE vs Psychic, Flying, Poison, Bug
    type_matrix[12, 16] = 0.0  # Immune: Ghost blocks Fighting entirely

    # --- Fire attacks (Row 13) ---
    type_matrix[13, [4, 8, 10, 15]] = 2.0  # SE vs Grass, Bug, Steel, Ice
    type_matrix[13, [0, 6, 13, 14]] = 0.5  # NVE vs Water, Rock, Fire, Dragon

    # --- Dragon attacks (Row 14) ---
    type_matrix[14, 14] = 2.0  # SE vs Dragon
    type_matrix[14, 10] = 0.5  # NVE vs Steel

    # --- Ice attacks (Row 15) ---
    type_matrix[15, [3, 5, 4, 14]] = 2.0  # SE vs Ground, Flying, Grass, Dragon
    type_matrix[15, [0, 10, 13, 15]] = 0.5  # NVE vs Water, Steel, Fire, Ice

    # --- Ghost attacks (Row 16) ---
    type_matrix[16, [1, 16]] = 2.0  # SE vs Psychic, Ghost
    type_matrix[16, 11] = 0.5  # NVE vs Dark
    type_matrix[16, 2] = 0.0  # Immune: Normal blocks Ghost entirely

    X_data = []
    y_data = []

    print(f"Creating {num_samples} universal 1v1 matchup rows...")

    for i in range(num_samples):
        p1 = master_df.sample(1).iloc[0]
        p2 = master_df.sample(1).iloc[0]

        p1_stats = p1[stat_cols].values.astype(float)
        p1_types = p1[type_cols].values.astype(float)

        p2_stats = p2[stat_cols].values.astype(float)
        p2_types = p2[type_cols].values.astype(float)

        # --- GAME RULES MATH (Target Y Calculation) ---
        # 1. Speed edge
        speed_diff = (p1["speed"] - p2["speed"]) * 0.01

        # 2. Type chart math lookup
        p1_active_types = np.where(p1_types == 1)[0]
        p2_active_types = np.where(p2_types == 1)[0]

        p1_modifier = 1.0
        for t1 in p1_active_types:
            for t2 in p2_active_types:
                p1_modifier *= type_matrix[t1, t2]

        p2_modifier = 1.0
        for t2 in p2_active_types:
            for t1 in p1_active_types:
                p2_modifier *= type_matrix[t2, t1]

        type_edge = p1_modifier - p2_modifier

        # 3. Base Stat Differential Edge
        p1_dmg = (p1["attack"] + p1["sp_attack"]) - (p2["defense"] + p2["sp_defense"])
        p2_dmg = (p2["attack"] + p2["sp_attack"]) - (p1["defense"] + p1["sp_defense"])
        stat_edge = (p1_dmg - p2_dmg) * 0.005

        # Calculate final advantage using a Sigmoid function
        total_raw_score = speed_diff + (type_edge * 1.5) + stat_edge
        y_advantage = 1 / (1 + np.exp(-total_raw_score))

        # Combined array features sizing: 6 stats + 17 types + 6 stats + 17 types = 46 inputs
        # Unpack the 1D arrays into a single list container, then convert to a numpy array
        combined_row = np.array(
            [*p1_stats, *p1_types, *p2_stats, *p2_types], dtype=float
        )

        X_data.append(combined_row)
        y_data.append(y_advantage)

    return np.array(X_data), np.array(y_data)


if __name__ == "__main__":
    data_folder = Path("model_dataset")
    output_folder = Path("model_output")

    X, y = generate_universal_matchups(
        data_folder / "stats_and_types.csv", num_samples=100000
    )

    np.save(output_folder / "X_offline_train.npy", X)
    np.save(output_folder / "y_offline_train.npy", y)
    print("Offline training data generation complete!")
