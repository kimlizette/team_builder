import logging
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from keras.callbacks import EarlyStopping
from keras.layers import Concatenate, Dense, Dropout, Input
from keras.models import Model
from keras.optimizers import Adam
from keras.regularizers import l2
from sklearn.metrics import accuracy_score, f1_score, mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from src import constants
from src.feature_engineering import transform_dominant_features

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


class PokemonNNTrainer:
    """
    Orchestrates the data pipeline and multi-task neural network training for Pokémon matchups.

    This class loads offline synthetic matchup data, preprocesses it, and constructs a
    dual-branch neural network. The network uses multi-task learning to simultaneously
    predict a continuous win probability and classify a categorical strategic scenario.
    """

    def __init__(self):
        """
        Initialises the trainer, defines file paths, and sets structural hyperparameters.
        """
        self.storage_dir = Path("storage")
        self.X_out_file = self.storage_dir / "X_offline_train.npy"
        self.y_out_file = self.storage_dir / "y_offline_train.npy"
        self.num_interaction = 36
        self.num_types = len(constants.TYPE_COLS)
        self.num_assets = 40
        self.scaler = StandardScaler()
        self.model = None
        self.history = None

        # Configuration hyper-parameters
        self.input_shape = ()
        self.test_size = 0.2
        self.random_state = 42

    def load_and_preprocess_data(
        self,
    ) -> tuple:
        """
        Loads, scales, and engineers features for the training and validation datasets.

        Reads the generated .npy tensors, splits them into training and validation sets,
        and fits a StandardScaler. Dynamically calculates the feature block sizes based
        on the constants and applies custom dominant-feature transformations.

        Returns:
            tuple: X_train, X_val, y_train, y_val
        """
        log.info("Loading dataset arrays")
        X = np.load(self.X_out_file)
        y = np.load(self.y_out_file)

        # Define the structure of a single Pokemon block
        pkmn_block = (
            ["stat_"] * 6
            + ["type_"] * self.num_types
            + ["defence_"] * self.num_types
            + ["attack_"] * self.num_types
        )

        # Build the full map based on concatenation order
        mock_feature_cols = (
            pkmn_block
            + ["asset_"] * self.num_assets
            + pkmn_block
            + ["asset_"] * self.num_assets
            + ["interaction_"] * self.num_interaction
        )

        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=self.test_size, random_state=self.random_state
        )

        # Scaling
        self.scaler = StandardScaler()
        X_train = self.scaler.fit_transform(X_train)
        X_val = self.scaler.transform(X_val)

        # Transform
        player_1_block_len = len(pkmn_block) + self.num_assets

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
        """
        Construction of a regularised, dual-branch, multi-task neural network.

        - Branch 1 (Stat): Processes standard biometric and asset features with L2 reg.
        - Branch 2 (Math): Processes the pre-calculated interaction matrix.
        The branches are concatenated to feed into two separate output heads: a continuous
        advantage output and a categorical tip output.

        Returns:
            Model: multi-task model
        """
        log.info("Constructing highly regularized multi-task network layers")

        stat_shape = (self.input_shape[0] - self.num_interaction,)
        math_shape = (self.num_interaction,)

        stat_input = Input(shape=stat_shape, name="stat_input")
        math_input = Input(shape=math_shape, name="math_input")

        # Stat Branch
        stat_branch = Dense(64, activation="relu", kernel_regularizer=l2(0.001))(
            stat_input
        )
        stat_branch = Dropout(0.3)(stat_branch)

        # Math Branch
        math_branch = Dense(32, activation="relu")(math_input)
        math_branch = Dense(32, activation="relu")(math_branch)

        # Concatenate
        combined = Concatenate()([stat_branch, math_branch])

        # Shared Decision Branch
        shared = Dense(64, activation="relu")(combined)

        # Multi-task Heads
        advantage_output = Dense(1, activation="sigmoid", name="advantage_output")(
            shared
        )
        tip_output = Dense(3, activation="softmax", name="tip_output")(shared)

        model = Model(
            inputs=[stat_input, math_input], outputs=[advantage_output, tip_output]
        )

        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss={
                "advantage_output": "huber",
                "tip_output": "sparse_categorical_crossentropy",
            },
            loss_weights={
                "advantage_output": 5.0,
                "tip_output": 1.0,
            },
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
        epochs: int = 50,
        batch_size: int = 128,
    ):
        """
        Executes the backpropagation loop for the multi-task network.

        Splits the unified feature arrays back into stat and math to feed the dual-input
        network architecture. Uses early stopping to prevent overfitting.

        Args:
            X_train (np.ndarray): preprocessed training feature matrix
            X_val (np.ndarray): preprocessed validation feature matrix
            y_train (np.ndarray): training target matrix (Advantage, Tip Class)
            y_val (np.ndarray): validation target matrix (Advantage, Tip Class)
            epochs (int, optional): max number of training epochs. Defaults to 50
            batch_size (int, optional): samples per gradient update. Defaults to 128
        """
        if self.model is None:
            self.build_model()

        # Split the data dynamically using self.num_interaction
        X_train_main = X_train[:, : -self.num_interaction]
        X_train_math = X_train[:, -self.num_interaction :]

        X_val_main = X_val[:, : -self.num_interaction]
        X_val_math = X_val[:, -self.num_interaction :]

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
        self._plot_learning_curves()
        self._evaluate_metrics(X_val_main, X_val_math, y_train, y_val)

    def _plot_learning_curves(self):
        """
        Generates and saves a two-panel visualization of the network's training history.

        Both the regression and classification heads are being plotted.
        """
        if self.history is None:
            log.error("No training context found")
            return
        log.info("Plotting regression and classification performance curves")

        plt.figure(figsize=(12, 5), facecolor="#f8f9fa")

        # Plot Head A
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
        plt.title("Win Advantage Head Loss")
        plt.xlabel("Epochs")
        plt.ylabel("Loss")
        plt.legend()
        plt.grid(True, linestyle=":", alpha=0.6)

        # Plot Head B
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
        plt.title("Tactical Tip Head Loss")
        plt.xlabel("Epochs")
        plt.ylabel("Loss")
        plt.legend()
        plt.grid(True, linestyle=":", alpha=0.6)

        plt.tight_layout()

        chart_out = self.storage_dir / "nn_training_evaluation.png"
        plt.savefig(chart_out, dpi=300, bbox_inches="tight")

    def _evaluate_metrics(
        self,
        X_val_main: np.ndarray,
        X_val_math: np.ndarray,
        y_train: np.ndarray,
        y_val: np.ndarray,
    ):
        """
        Calculates baselines and evaluation metrics for the thesis placeholders.

        Args:
            X_val_main (np.ndarray): array of validation features excluding interaction features.
            X_val_math (np.ndarray): array of validation interaction features.
            y_train (np.ndarray): array of training targets.
            y_val (np.ndarray): array of validation targets.
        """
        log.info("Calculating evaluation metrics and baselines")

        # Predictions
        preds = self.model.predict([X_val_main, X_val_math])
        pred_advantage = preds[0].flatten()
        pred_tips = np.argmax(preds[1], axis=-1)

        y_val_advantage = y_val[:, 0]
        y_val_tips = y_val[:, 1]
        y_train_advantage = y_train[:, 0]
        y_train_tips = y_train[:, 1]

        # Regression
        mean_adv = np.mean(y_train_advantage)
        baseline_pred_adv = np.full_like(y_val_advantage, mean_adv)

        baseline_mae = mean_absolute_error(y_val_advantage, baseline_pred_adv)
        model_mae = mean_absolute_error(y_val_advantage, pred_advantage)
        mae_reduction = ((baseline_mae - model_mae) / baseline_mae) * 100

        # Classification
        majority_class = np.bincount(y_train_tips.astype(int)).argmax()
        baseline_pred_tips = np.full_like(y_val_tips, majority_class)

        baseline_acc = accuracy_score(y_val_tips, baseline_pred_tips)
        model_acc = accuracy_score(y_val_tips, pred_tips)
        model_f1_macro = f1_score(y_val_tips, pred_tips, average="macro")

        log.info("Regression")
        log.info(f"Baseline MAE: {baseline_mae:.4f}")
        log.info(f"MTL Model MAE: {model_mae:.4f}")
        log.info(f"MAE Reduction: {mae_reduction:.2f}%\n")

        log.info("Classification")
        log.info(f"Baseline Accuracy: {baseline_acc * 100:.2f}%")
        log.info(f"MTL Model Accuracy: {model_acc * 100:.2f}%")
        log.info(f"Model Macro-F1: {model_f1_macro:.4f}")
