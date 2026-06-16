import numpy as np
import tensorflow as tf
import joblib
from pathlib import Path

data_folder = Path("model_output")

# Load your trained runtime modules
model = tf.keras.models.load_model(
    data_folder / "pokemon_matchup_evaluator.h5", compile=False
)
scaler = joblib.load(data_folder / "stat_scaler.pkl")

# 1. Define real baseline stats [hp, attack, defense, sp_attack, sp_defense, speed]
blastoise_stats = np.array([[79, 83, 100, 85, 105, 78]])
charizard_stats = np.array([[78, 84, 78, 109, 85, 100]])

# 2. Normalize the stats using the exact training weights
scaled_p1_stats = scaler.transform(blastoise_stats)
scaled_p2_stats = scaler.transform(charizard_stats)

# 3. Initialize your 46-column vector input row
input_vector = np.zeros((1, 46))

# Inject the normalized stats back into their respective slots
input_vector[0, 0:6] = scaled_p1_stats
input_vector[0, 23:29] = scaled_p2_stats

# 4. Turn on the exact type flags using the correct layout offsets
input_vector[0, 6] = 1.0  # Player 1: Water (6 + 0)
input_vector[0, 42] = 1.0  # Player 2: Fire (29 + 13)

# 5. Execute evaluation pass
score = model.predict(input_vector)[0][0]
print(f"Realistic Predicted Win Probability (Water vs Fire): {score:.2%}")
