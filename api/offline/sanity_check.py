import logging
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf

from src import constants

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


class PipelineSanityChecker:
    def __init__(self, storage_dir: Path = Path("storage")):
        self.storage_dir = storage_dir

    def run_validation(self) -> float:
        """
        Dynamically builds a validation vector using actual database schema alignments.
        """
        log.info("Initialising dynamic model sanity check deployment")

        model_path = self.storage_dir / "matchup_evaluator.keras"
        scaler_path = self.storage_dir / "stat_scaler.pkl"

        if not model_path.exists() or not scaler_path.exists():
            log.error("Sanity check aborted: Missing weights in storage.")
            raise FileNotFoundError("Run the full training pipeline before validating.")

        model = tf.keras.models.load_model(model_path, compile=False)
        scaler = joblib.load(scaler_path)

        try:
            csv_path = self.storage_dir.parent / "data" / "pokemon_clean.csv"
            if not csv_path.exists():
                csv_path = self.storage_dir / "pool.csv"
            master_df = pd.read_csv(csv_path)
        except Exception as e:
            log.critical(f"Could not load data schema for mapping: {e}")
            return 0.0

        ability_cols = [col for col in master_df.columns if col.startswith("ability_")]
        move_cols = [col for col in master_df.columns if col.startswith("move_")]
        bio_feature_cols = (
            constants.STATS_COLS + constants.TYPE_COLS + ability_cols + move_cols
        )

        num_bio_features = len(bio_feature_cols)
        num_asset_features = (326 - (num_bio_features * 2)) // 2

        log.info(
            f"Bio Features={num_bio_features} | Asset Features={num_asset_features}"
        )

        my_bio = np.zeros(num_bio_features)
        enemy_bio = np.zeros(num_bio_features)
        my_asset = np.zeros(num_asset_features)
        enemy_asset = np.zeros(num_asset_features)

        base_stats = np.array([[60, 60, 60, 60, 60, 60]])
        scaled_stats = scaler.transform(base_stats)[0]

        my_bio[0:6] = scaled_stats
        enemy_bio[0:6] = scaled_stats

        clean_bio_cols = [str(col).strip().lower() for col in bio_feature_cols]

        p1_type = "type_water" if "type_water" in clean_bio_cols else "water"
        p2_type = "type_fire" if "type_fire" in clean_bio_cols else "fire"

        if p1_type in clean_bio_cols:
            my_bio[clean_bio_cols.index(p1_type)] = 1.0
        if p2_type in clean_bio_cols:
            enemy_bio[clean_bio_cols.index(p2_type)] = 1.0

        input_vector = np.concatenate(
            [my_bio, my_asset, enemy_bio, enemy_asset]
        ).reshape(1, 326)

        adv_preds, tip_preds = model.predict(input_vector, verbose=0)
        score = float(adv_preds[0][0])
        predicted_tip_class = int(np.argmax(tip_preds, axis=1)[0])

        log.info(f"Sanity Check Verification Matrix")
        log.info(f"Predicted Win Probability: {score:.2%}")
        log.info(f"Activated AI Strategic Class ID: {predicted_tip_class}")

        return score
