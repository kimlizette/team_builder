# offline/train_nn.py
import logging
from pathlib import Path
import numpy as np
import joblib
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout, Input
from tensorflow.keras.callbacks import EarlyStopping

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


class PokemonNNTrainer:
    def __init__(self):
        self.storage_dir = Path("storage")
        self.X_out_file = self.storage_dir / "X_offline_train.npy"
        self.y_out_file = self.storage_dir / "y_offline_train.npy"

        # Configuration hyper-parameters
        self.input_shape = (46,)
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

        # Train/Validation Split
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=self.test_size, random_state=self.random_state
        )

        # Player 1 stats are indices [0:6], Player 2 stats are indices [23:29]
        X_train[:, 0:6] = self.scaler.fit_transform(X_train[:, 0:6])
        X_train[:, 23:29] = self.scaler.transform(X_train[:, 23:29])

        X_val[:, 0:6] = self.scaler.transform(X_val[:, 0:6])
        X_val[:, 23:29] = self.scaler.transform(X_val[:, 23:29])

        # Cache the calibrated scaler instance immediately
        scaler_out = self.storage_dir / "stat_scaler.pkl"
        joblib.dump(self.scaler, scaler_out)

        return X_train, X_val, y_train, y_val

    def build_model(self) -> Sequential:
        """Assembles the Keras deep sequential layers blueprint."""
        log.info("Constructing network layer configurations")
        model = Sequential(
            [
                Input(shape=self.input_shape),
                Dense(128, activation="relu"),
                Dropout(0.1),
                Dense(64, activation="relu"),
                Dropout(0.1),
                Dense(32, activation="relu"),
                Dense(1, activation="sigmoid"),
            ]
        )

        model.compile(optimizer="adam", loss="mse", metrics=["mae"])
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

        # Wire up early stopping monitors
        early_stop = EarlyStopping(
            monitor="val_loss", patience=4, restore_best_weights=True
        )

        log.info("Initiating backpropagation training loops")
        self.history = self.model.fit(
            X_train,
            y_train,
            validation_data=(X_val, y_val),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=[early_stop],
            verbose=1,
        )

        # Save weights binaries
        model_out = self.storage_dir / "matchup_evaluator.h5"
        self.model.save(model_out)

    def plot_learning_curves(self):
        if self.history is None:
            log.error("No training context found. Run .train() before plotting curves.")
            return

        log.info("Plotting learning progression performance curves")

        plt.figure(figsize=(10, 5), facecolor="#f8f9fa")
        plt.plot(
            self.history.history["loss"],
            label="Training Loss (MSE)",
            color="#ff758f",
            linewidth=2.5,
        )
        plt.plot(
            self.history.history["val_loss"],
            label="Validation Loss (MSE)",
            color="#3a86ff",
            linewidth=2.5,
            linestyle="--",
        )

        plt.title(
            "Neural Network Matchup Evaluator Learning Curves",
            fontsize=14,
            fontweight="bold",
            pad=15,
        )
        plt.xlabel("Epochs Trained", fontsize=11, labelpad=10)
        plt.ylabel("Loss Score Value", fontsize=11, labelpad=10)
        plt.legend(frameon=True, facecolor="white", edgecolor="none")
        plt.grid(True, linestyle=":", alpha=0.6)

        chart_out = self.storage_dir / "nn_training_evaluation.png"
        plt.savefig(chart_out, dpi=300, bbox_inches="tight")
