import logging
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from tensorflow.keras.callbacks import EarlyStopping
from tensorflow.keras.layers import Concatenate, Dense, Dropout, Input
from tensorflow.keras.models import Model
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.regularizers import l2

from src import constants
from src.feature_engineering import transform_dominant_features

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


class PokemonNNTrainer:
    def __init__(self):
        self.storage_dir = Path("storage")
        self.X_out_file = self.storage_dir / "X_offline_train.npy"
        self.y_out_file = self.storage_dir / "y_offline_train.npy"

        self.num_interaction = 18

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

        # 1. Calculate dimensions dynamically
        NUM_TYPES = len(constants.TYPE_COLS)
        NUM_ASSETS = 40

        # Calculate how much space is left for the bio block
        # Total = (2 * Bio) + (2 * Assets) + Interaction
        # Bio_Block = (Total - (2 * Assets) - Interaction) / 2
        total_features = X.shape[1]
        bio_len_per_pkmn = (
            total_features - (2 * NUM_ASSETS) - self.num_interaction
        ) // 2

        # Define the structure of a SINGLE Pokemon block
        # Order: Stats(6), Types(N), Defense(N), Attack(N), Ability(...)
        pkmn_block = (
            ["stat_"] * 6
            + ["type_"] * NUM_TYPES
            + ["defense_"] * NUM_TYPES
            + ["attack_"] * NUM_TYPES
            # + ["ability_"] * (bio_len_per_pkmn - 6 - (3 * NUM_TYPES))
        )

        # Build the full map based on your concatenation order:
        # [p1_bio, p1_asset, p2_bio, p2_asset, interaction]
        mock_feature_cols = (
            pkmn_block
            + ["asset_"] * NUM_ASSETS
            + pkmn_block
            + ["asset_"] * NUM_ASSETS
            + ["interaction_"] * self.num_interaction
        )

        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=self.test_size, random_state=self.random_state
        )

        # 2. Scaling (Now includes interaction features)
        self.scaler = StandardScaler()
        # Scale everything except the binary interaction/type flags if preferred,
        # but scaling everything is safer for NNs.
        X_train = self.scaler.fit_transform(X_train)
        X_val = self.scaler.transform(X_val)

        # 3. Transform (Keep your existing dominant feature logic)
        # Note: 'player_1_block_length' is the bio block + asset block
        player_1_block_len = len(pkmn_block) + NUM_ASSETS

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

        log.info("Constructing highly regularized multi-task network layers")

        stat_shape = (self.input_shape[0] - 36,)
        math_shape = (self.num_interaction,)

        stat_input = Input(shape=stat_shape, name="stat_input")
        math_input = Input(shape=math_shape, name="math_input")

        # 2. Stat Branch: Focuses on "Raw Power"
        stat_branch = Dense(64, activation="relu", kernel_regularizer=l2(0.001))(
            stat_input
        )
        stat_branch = Dropout(0.3)(stat_branch)

        # 3. Math Branch: Focuses on "Type Interaction"
        # This branch is "forced" to learn the Type Chart logic
        math_branch = Dense(32, activation="relu")(math_input)
        math_branch = Dense(32, activation="relu")(math_branch)

        # 4. Concatenate: Combine "Raw Power" with "Symbolic Logic"
        combined = Concatenate()([stat_branch, math_branch])

        # 5. Decision Branch
        shared = Dense(64, activation="relu")(combined)
        advantage_output = Dense(1, activation="sigmoid", name="advantage_output")(
            shared
        )
        tip_output = Dense(4, activation="softmax", name="tip_output")(shared)

        model = Model(
            inputs=[stat_input, math_input], outputs=[advantage_output, tip_output]
        )

        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss={
                "advantage_output": "huber",  # More robust than MSE
                "tip_output": "sparse_categorical_crossentropy",
            },
            loss_weights={
                "advantage_output": 5.0,
                "tip_output": 1.0,
            },  # Slightly more balance
            metrics={"advantage_output": "mae", "tip_output": "accuracy"},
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

        # 1. Split the data
        X_train_main = X_train[:, :-36]
        raw_train_math = X_train[:, -36:]

        X_val_main = X_val[:, :-36]
        raw_val_math = X_val[:, -36:]

        X_train_math = raw_train_math[:, :18] - raw_train_math[:, 18:]
        X_val_math = raw_val_math[:, :18] - raw_val_math[:, 18:]

        early_stop = EarlyStopping(
            monitor="val_loss",
            patience=5,
            mode="min",
            restore_best_weights=True,
        )

        log.info("Initiating backpropagation multi-task training loops")
        self.history = self.model.fit(
            x=[X_train_main, X_train_math],
            y={"advantage_output": y_train[:, 0], "tip_output": y_train[:, 1]},
            validation_data=(
                [X_val_main, X_val_math],
                {"advantage_output": y_val[:, 0], "tip_output": y_val[:, 1]},
            ),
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
