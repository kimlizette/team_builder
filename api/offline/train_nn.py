import logging
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from tensorflow.keras.callbacks import EarlyStopping
from tensorflow.keras.layers import Dense, Dropout, Input
from tensorflow.keras.models import Model
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.regularizers import l2

from src.feature_engineering import transform_dominant_features

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


class PokemonNNTrainer:
    def __init__(self):
        self.storage_dir = Path("storage")
        self.X_out_file = self.storage_dir / "X_offline_train.npy"
        self.y_out_file = self.storage_dir / "y_offline_train.npy"

        # Configuration hyper-parameters
        self.input_shape = ()
        self.test_size = 0.2
        self.random_state = 42

        # Placeholders for states
        self.scaler = StandardScaler()
        self.model = None
        self.history = None

    def load_and_preprocess_data(self):
        log.info("Loading dataset arrays")
        X = np.load(self.X_out_file)
        y = np.load(self.y_out_file)

        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=self.test_size, random_state=self.random_state
        )

        player_1_block_len = X_train.shape[1] // 2

        p2_stat_start = player_1_block_len
        p2_stat_end = p2_stat_start + 6

        # Scale Player 1 Stats
        X_train[:, 0:6] = self.scaler.fit_transform(X_train[:, 0:6])
        X_val[:, 0:6] = self.scaler.transform(X_val[:, 0:6])

        # Scale Player 2 Stats
        X_train[:, p2_stat_start:p2_stat_end] = self.scaler.transform(
            X_train[:, p2_stat_start:p2_stat_end]
        )
        X_val[:, p2_stat_start:p2_stat_end] = self.scaler.transform(
            X_val[:, p2_stat_start:p2_stat_end]
        )

        scaler_out = self.storage_dir / "stat_scaler.pkl"
        joblib.dump(self.scaler, scaler_out)

        log.info("Applying Type-Dominant Feature Engineering over training arrays")

        # Mock list that matches the order of the columns
        mock_feature_cols = (
            ["stat_"] * 6
            + ["type_"] * 17
            + ["defense_"] * 17
            + ["attack_"] * 17
            + ["ability_"] * (player_1_block_len - 6 - 17 - 17 - 17 - 40)
        )

        X_train = transform_dominant_features(
            X_train,
            bio_feature_cols=mock_feature_cols,
            player_1_block_length=player_1_block_len,
        )

        X_val = transform_dominant_features(
            X_val,
            bio_feature_cols=mock_feature_cols,
            player_1_block_length=player_1_block_len,
        )

        self.input_shape = (X_train.shape[1],)

        return X_train, X_val, y_train, y_val

    def build_model(self) -> Model:
        from tensorflow.keras.regularizers import l2

        log.info("Constructing highly regularized multi-task network layers")

        inputs = Input(shape=self.input_shape, name="battle_features")

        shared = Dense(64, activation="relu", kernel_regularizer=l2(0.001))(inputs)
        shared = Dropout(0.5)(shared)

        shared = Dense(32, activation="relu", kernel_regularizer=l2(0.001))(shared)
        shared = Dropout(0.5)(shared)

        shared = Dense(16, activation="relu", kernel_regularizer=l2(0.001))(shared)

        # Split Outputs
        advantage_output = Dense(1, activation="sigmoid", name="advantage_output")(
            shared
        )
        tip_output = Dense(4, activation="softmax", name="tip_output")(shared)

        model = Model(inputs=inputs, outputs=[advantage_output, tip_output])

        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss={
                "advantage_output": "mse",
                "tip_output": "sparse_categorical_crossentropy",
            },
            loss_weights={"advantage_output": 10.0, "tip_output": 1.0},
        )

        self.model = model
        return model

    def train(
        self,
        X_train: np.ndarray,
        X_val: np.ndarray,
        y_train: np.ndarray,
        y_val: np.ndarray,
        epochs: int = 40,
        batch_size: int = 128,
    ):
        if self.model is None:
            self.build_model()

        early_stop = EarlyStopping(
            monitor="val_loss",
            patience=5,
            mode="min",
            restore_best_weights=True,
        )

        y_train_dict = {"advantage_output": y_train[:, 0], "tip_output": y_train[:, 1]}
        y_val_dict = {"advantage_output": y_val[:, 0], "tip_output": y_val[:, 1]}

        log.info("Initiating backpropagation multi-task training loops")
        self.history = self.model.fit(
            X_train,
            y_train_dict,
            validation_data=(X_val, y_val_dict),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=[early_stop],
            verbose=1,
        )

        model_out = self.storage_dir / "matchup_evaluator.keras"
        self.model.save(model_out)

    def plot_learning_curves(self):
        if self.history is None:
            log.error("No training context found. Run .train() before plotting curves.")
            return

        log.info("Plotting split regression and classification performance curves")

        plt.figure(figsize=(12, 5), facecolor="#f8f9fa")

        # Plot Head A: Win Advantage Loss Progression
        plt.subplot(1, 2, 1)
        plt.plot(
            self.history.history["advantage_output_loss"],
            label="Train Advantage Loss",
            color="#ff758f",
            linewidth=2,
        )
        plt.plot(
            self.history.history["val_advantage_output_loss"],
            label="Val Advantage Loss",
            color="#3a86ff",
            linewidth=2,
            linestyle="--",
        )
        plt.title("Win Advantage Head Loss (MSE)")
        plt.xlabel("Epochs")
        plt.ylabel("Loss")
        plt.legend()
        plt.grid(True, linestyle=":", alpha=0.6)

        # Plot Head B: Tactical Tip Loss Progression
        plt.subplot(1, 2, 2)
        plt.plot(
            self.history.history["tip_output_loss"],
            label="Train Tip Loss",
            color="#4cc9f0",
            linewidth=2,
        )
        plt.plot(
            self.history.history["val_tip_output_loss"],
            label="Val Tip Loss",
            color="#7209b7",
            linewidth=2,
            linestyle="--",
        )
        plt.title("Tactical Tip Head Loss (Cross-Entropy)")
        plt.xlabel("Epochs")
        plt.ylabel("Loss")
        plt.legend()
        plt.grid(True, linestyle=":", alpha=0.6)

        plt.tight_layout()
        chart_out = self.storage_dir / "nn_training_evaluation.png"
        plt.savefig(chart_out, dpi=300, bbox_inches="tight")
