import logging
from pathlib import Path

import joblib
import numpy as np
import tensorflow as tf

from src import constants
from src.feature_engineering import transform_dominant_features

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


class PipelineSanityChecker:
    def __init__(self, storage_dir: Path = Path("storage")):
        self.storage_dir = storage_dir

    def run_validation(self) -> float:
        log.info("Initialising dynamic model sanity check deployment")

        model_path = self.storage_dir / "matchup_evaluator.keras"
        scaler_path = self.storage_dir / "stat_scaler.pkl"

        if not model_path.exists() or not scaler_path.exists():
            log.error("Sanity check aborted: Missing weights in storage.")
            raise FileNotFoundError("Run the full training pipeline before validating.")

        model = tf.keras.models.load_model(model_path, compile=False)
        scaler = joblib.load(scaler_path)

        base_stats = np.array([[60, 60, 60, 60, 60, 60]])
        scaled_stats = scaler.transform(base_stats)[0]

        input_vector = np.zeros((1, 326))
        input_vector[0, 0:6] = scaled_stats  # Player 1 Stats
        input_vector[0, 123:129] = (
            scaled_stats  # Player 2 Stats (Starts exactly at 123)
        )

        p1_target = "water"
        p2_target = "fire"
        clean_type_cols = [str(col).strip().lower() for col in constants.TYPE_COLS]

        p1_local_idx = None
        p2_local_idx = None

        for idx, col in enumerate(clean_type_cols):
            if "against" in col:
                continue

            if col == p1_target or col == f"type_{p1_target}":
                p1_local_idx = idx
            if col == p2_target or col == f"type_{p2_target}":
                p2_local_idx = idx

        if p1_local_idx is not None and p2_local_idx is not None:
            water_global_idx = 6 + p1_local_idx
            fire_global_idx = 123 + 6 + p2_local_idx

            input_vector[0, water_global_idx] = 1.0
            input_vector[0, fire_global_idx] = 1.0
            log.info(f" P1 Index {water_global_idx} | P2 Index {fire_global_idx}")
        else:
            log.error("Type mapping matching failed in sanity checker.")

        input_vector = transform_dominant_features(input_vector)

        adv_preds, tip_preds = model.predict(input_vector, verbose=0)
        score = float(adv_preds[0][0])
        predicted_tip_class = int(np.argmax(tip_preds, axis=1)[0])

        log.info(f"Predicted Win Probability: {score:.2%}")
        log.info(f"Activated AI Strategic Class ID: {predicted_tip_class}")

        return score
