import pandas as pd
import joblib

from sklearn.ensemble import RandomForestRegressor
from sklearn.ensemble import IsolationForest
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

# Load dataset
df = pd.read_csv("dataset/cloud_usage.csv")

# -----------------------------
# Cost Prediction Model
# -----------------------------
X = df[["CPU", "Memory", "Storage", "Network", "AutoScaling"]]
y = df["MonthlyCost"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

cost_model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

cost_model.fit(X_train, y_train)

prediction = cost_model.predict(X_test)
mae = mean_absolute_error(y_test, prediction)
r2 = r2_score(y_test, prediction)

print(f"Mean Absolute Error: {mae:.2f}")
print(f"R2 Score: {r2:.4f}")


joblib.dump(cost_model, "model/cost_model.pkl")

# -----------------------------
# AI Anomaly Detection Model
# -----------------------------
anomaly_model = IsolationForest(
    contamination=0.10,
    random_state=42
)

anomaly_model.fit(X)

joblib.dump(anomaly_model, "model/anomaly_model.pkl")

print("✅ Both AI Models Saved Successfully!")