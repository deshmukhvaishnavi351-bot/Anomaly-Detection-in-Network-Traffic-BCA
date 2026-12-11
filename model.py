import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

# Load Dataset
data = pd.read_csv("dataset.csv")

# Convert text into numbers
data["protocol"] = data["protocol"].map({
    "TCP": 0,
    "UDP": 1
})

data["label"] = data["label"].map({
    "Normal": 0,
    "Anomaly": 1
})

# Select features
X = data[["duration", "src_bytes", "dst_bytes", "protocol"]]
y = data["label"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42, stratify=y
)

# Create Machine Learning Model
model = RandomForestClassifier(random_state=42)

# Train Model
model.fit(X_train, y_train)

# Test Model
predictions = model.predict(X_test)

# Accuracy
accuracy = accuracy_score(y_test, predictions)

print("================================")
print("NETWORK ANOMALY DETECTION")
print("================================")

print("Model Training Completed!")
import joblib

joblib.dump(model, "model.pkl")
print("Model Saved Successfully!")

print("Accuracy:", accuracy * 100, "%")

print("================================")

# Check new network traffic
new_data = pd.DataFrame(
    [[5, 5000, 100, 1]],
    columns=["duration", "src_bytes", "dst_bytes", "protocol"]
)

result = model.predict(new_data)

if result[0] == 1:
    print("ALERT! Anomalous Traffic Detected")
else:
    print("Normal Network Traffic")