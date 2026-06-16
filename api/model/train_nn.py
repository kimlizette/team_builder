import numpy as np
import joblib
from pathlib import Path
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout, Input
from tensorflow.keras.callbacks import EarlyStopping
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt

data_folder = Path("model_output")

print("Loading dataset arrays from storage...")
X = np.load(data_folder / "X_offline_train.npy")
y = np.load(data_folder / "y_offline_train.npy")

# Split into an 80% training set and a 20% validation verification set
X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)

# --- STAT DATA SCALING ---
# We isolate and scale only the baseline combat stats, leaving the 0/1 binary types untouched.
# Player 1 stats are columns [0:6], Player 2 stats are columns [23:29]
scaler = StandardScaler()
X_train[:, 0:6] = scaler.fit_transform(X_train[:, 0:6])
X_train[:, 23:29] = scaler.transform(X_train[:, 23:29])

X_val[:, 0:6] = scaler.transform(X_val[:, 0:6])
X_val[:, 23:29] = scaler.transform(X_val[:, 23:29])

# Save this specific scaler instance inside your dataset folder!
joblib.dump(scaler, data_folder / "stat_scaler.pkl")
print("Saved stat_scaler.pkl to dataset folder.")

# --- MODEL ARCHITECTURE ---
model = Sequential(
    [
        Input(shape=(46,)),  # Clean, explicit initialization layer for your 46 columns
        Dense(128, activation="relu"),
        Dropout(0.1),
        Dense(64, activation="relu"),
        Dropout(0.1),
        Dense(32, activation="relu"),
        Dense(
            1, activation="sigmoid"
        ),  # Outputs a clean scalar edge probability between 0 and 1
    ]
)

model.compile(optimizer="adam", loss="mse", metrics=["mae"])

# Setup Early Stopping to automatically cease execution if validation loss plateaus
early_stop = EarlyStopping(monitor="val_loss", patience=4, restore_best_weights=True)

print("Beginning model training cycles...")

# CRITICAL CHANGE HERE: Assign the training run to the 'history' variable!
history = model.fit(
    X_train,
    y_train,
    validation_data=(X_val, y_val),
    epochs=40,
    batch_size=128,
    callbacks=[early_stop],
)

model.save(data_folder / "pokemon_matchup_evaluator.h5")

print(f"Success! 'pokemon_matchup_evaluator.h5' has been saved to {data_folder}/")


plt.figure(figsize=(10, 5))
plt.plot(history.history["loss"], label="Training Loss (MSE)")
plt.plot(history.history["val_loss"], label="Validation Loss (MSE)")
plt.title("Neural Network Matchup Evaluator Learning Curves")
plt.xlabel("Epochs")
plt.ylabel("Loss")
plt.legend()
plt.grid(True)

plt.savefig(data_folder / "nn_training_evaluation.png")
print(f"Chart successfully exported to {data_folder}/nn_training_evaluation.png")
