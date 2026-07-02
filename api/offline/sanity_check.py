import logging
from pathlib import Path

import joblib
import numpy as np
import tensorflow as tf

from src import constants

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


class PipelineSanityChecker:
    def __init__(self):
        self.storage_dir = Path("storage")

    def run_validation(self) -> float:
        log.info("Initialising model sanity check deployment")

        model_path = self.storage_dir / "matchup_evaluator.keras"
        scaler_path = self.storage_dir / "stat_scaler.pkl"

        if not model_path.exists() or not scaler_path.exists():
            log.error(
                "Sanity check aborted: Missing trained model or scaler weights in storage."
            )
            raise FileNotFoundError("Run the full training pipeline before validating.")

        # Load weights without compiling
        model = tf.keras.models.load_model(model_path, compile=False)
        scaler = joblib.load(scaler_path)

        # 1. Real baseline stats [hp, attack, defense, sp_attack, sp_defense, speed]
        blastoise_stats = np.array([[79, 83, 100, 85, 105, 78]])
        charizard_stats = np.array([[78, 84, 78, 109, 85, 100]])

        # 2. Scale stats using the training metrics weights
        scaled_p1_stats = scaler.transform(blastoise_stats)
        scaled_p2_stats = scaler.transform(charizard_stats)

        # 3. Assemble the 46-dimensional input row
        input_vector = np.zeros((1, 46))
        input_vector[0, 0:6] = scaled_p1_stats
        input_vector[0, 23:29] = scaled_p2_stats

        # 4. Turn on type one-hot vectors using constants alignment offsets
        # Water is index 0 in TYPE_COLS (Global offset = 6)
        water_idx = 6 + constants.TYPE_COLS.index("water")
        # Fire is index 13 in TYPE_COLS (Global enemy offset = 29)
        fire_idx = 29 + constants.TYPE_COLS.index("fire")

        input_vector[0, water_idx] = 1.0
        input_vector[0, fire_idx] = 1.0

        # 5. Predict
        score = model.predict(input_vector, verbose=0)[0][0]
        print(f" Water vs Fire Win Probability: {score:.2%}")

        return score
