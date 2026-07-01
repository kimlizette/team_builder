import logging
from pathlib import Path
import numpy as np
import joblib
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from tensorflow.keras.models import Model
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
        self.input_shape = (326,)
        self.test_size = 0.2
        self.random_state = 42

        # Placeholders for states
        self.scaler = StandardScaler()
        self.model = None
        self.history = None

    def load_and_preprocess_data(self):
        log.info("Loading dataset arrays")
        X = np.load(self.X_out_file)
        y = np.load(self.y_out_file)  # Shape is now (num_samples, 2)

        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=self.test_size, random_state=self.random_state
        )

        X_train[:, 0:6] = self.scaler.fit_transform(X_train[:, 0:6])
        X_train[:, 163:169] = self.scaler.transform(X_train[:, 163:169])

        X_val[:, 0:6] = self.scaler.transform(X_val[:, 0:6])
        X_val[:, 163:169] = self.scaler.transform(X_val[:, 163:169])

        scaler_out = self.storage_dir / "stat_scaler.pkl"
        joblib.dump(self.scaler, scaler_out)

        return X_train, X_val, y_train, y_val

    def build_model(self) -> Model:
        log.info("Constructing multi-task functional network layers")

        # 1. Shared Base Representation Layers
        inputs = Input(shape=self.input_shape, name="battle_features")
        shared = Dense(128, activation="relu")(inputs)
        shared = Dropout(0.3)(shared)
        shared = Dense(64, activation="relu")(shared)
        shared = Dropout(0.3)(shared)
        shared = Dense(32, activation="relu")(shared)

        # 2. Split Outputs (Heads)
        advantage_output = Dense(1, activation="sigmoid", name="advantage_output")(
            shared
        )
        tip_output = Dense(3, activation="softmax", name="tip_output")(shared)

        # 3. Instantiate Model
        model = Model(inputs=inputs, outputs=[advantage_output, tip_output])

        # 4. Multi-Loss Compilation
        model.compile(
            optimizer="adam",
            loss={
                "advantage_output": "mse",
                "tip_output": "sparse_categorical_crossentropy",
            },
            loss_weights={"advantage_output": 1.0, "tip_output": 0.5},
            metrics={"advantage_output": ["mae"], "tip_output": ["accuracy"]},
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
            monitor="val_loss", patience=4, restore_best_weights=True
        )

        # ─── SPLIT THE MULTI-TASK LABELS FOR EACH HEAD ───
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
