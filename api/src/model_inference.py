import io
import zipfile
from pathlib import Path

import h5py
import numpy as np


def _relu(x: np.ndarray) -> np.ndarray:
    return np.maximum(x, 0.0)


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


def _softmax(x: np.ndarray) -> np.ndarray:
    shifted = x - np.max(x, axis=-1, keepdims=True)
    exp = np.exp(shifted)
    return exp / np.sum(exp, axis=-1, keepdims=True)


class KerasMatchupModel:
    """Lightweight pure-NumPy inference wrapper for matchup_evaluator.keras.

    Executes the exact Functional MLP architecture stored in the Keras archive
    without requiring TensorFlow at runtime, keeping RAM usage well under 512 MB.
    """

    _LAYER_KEYS = ("dense", "dense_1", "dense_2", "dense_3", "dense_4", "dense_5")

    def __init__(self, model_path: Path):
        self.weights: dict[str, tuple[np.ndarray, np.ndarray]] = {}
        with zipfile.ZipFile(model_path, "r") as archive:
            weights_bytes = archive.read("model.weights.h5")

        with h5py.File(io.BytesIO(weights_bytes), "r") as h5_file:
            for key in self._LAYER_KEYS:
                kernel = np.asarray(h5_file[f"layers/{key}/vars/0"][()], dtype=np.float32)
                bias = np.asarray(h5_file[f"layers/{key}/vars/1"][()], dtype=np.float32)
                self.weights[key] = (kernel, bias)

    def predict(self, inputs, verbose: int = 0) -> list[np.ndarray]:
        stat_input = np.asarray(inputs[0], dtype=np.float32)
        math_input = np.asarray(inputs[1], dtype=np.float32)

        w0, b0 = self.weights["dense"]
        h_stat = _relu(stat_input @ w0 + b0)

        w1, b1 = self.weights["dense_1"]
        h_math = _relu(math_input @ w1 + b1)

        w2, b2 = self.weights["dense_2"]
        h_math = _relu(h_math @ w2 + b2)

        merged = np.concatenate([h_stat, h_math], axis=-1)

        w3, b3 = self.weights["dense_3"]
        h_shared = _relu(merged @ w3 + b3)

        w4, b4 = self.weights["dense_4"]
        adv_output = _sigmoid(h_shared @ w4 + b4)

        w5, b5 = self.weights["dense_5"]
        tip_output = _softmax(h_shared @ w5 + b5)

        return [adv_output, tip_output]


def load_matchup_model(model_path: Path) -> KerasMatchupModel:
    return KerasMatchupModel(model_path)
