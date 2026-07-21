import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (classification_report, confusion_matrix,
                              accuracy_score, f1_score, ConfusionMatrixDisplay)

DATA_PATH = r"E:\cyber_threat_analytics\data\featured_login_data.csv"
MODEL_DIR = r"E:\cyber_threat_analytics\models"
VIZ_DIR = r"E:\cyber_threat_analytics\visuals"
FINAL_CSV = r"E:\cyber_threat_analytics\data\final_predictions_for_powerbi.csv"

df = pd.read_csv(DATA_PATH)

FEATURE_COLS = [
    "Failed_Attempts", "Session_Duration", "Geo_Distance", "Login_Hour",
    "Login_Status_Bin", "VPN_Used_Bin", "New_Device_Bin", "Is_Odd_Hour_Bin",
    "Country_Freq", "Device_Type_Freq", "Browser_Freq", "Operating_System_Freq",
    "Away_From_Home_Country",
]
TARGET_COL = "Risk_Level"

X = df[FEATURE_COLS]
y_raw = df[TARGET_COL]

le = LabelEncoder()
y = le.fit_transform(y_raw)  # High/Low/Medium -> alphabetical ints

X_train, X_test, y_train, y_test, idx_train, idx_test = train_test_split(
    X, y, df.index, test_size=0.2, random_state=42, stratify=y
)

model = RandomForestClassifier(
    n_estimators=300, max_depth=12, min_samples_leaf=3,
    class_weight="balanced", random_state=42, n_jobs=-1
)
model.fit(X_train, y_train)

# --- Evaluation ---
y_pred = model.predict(X_test)
acc = accuracy_score(y_test, y_pred)
f1_macro = f1_score(y_test, y_pred, average="macro")

print("===== MODEL EVALUATION =====")
print(f"Accuracy       : {acc:.3f}")
print(f"Macro F1-score : {f1_macro:.3f}\n")
print(classification_report(y_test, y_pred, target_names=le.classes_))

# --- Confusion matrix chart ---
cm = confusion_matrix(y_test, y_pred)
fig, ax = plt.subplots(figsize=(5.5, 5))
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=le.classes_)
disp.plot(ax=ax, cmap="Blues", colorbar=False)
ax.set_title("Confusion Matrix - Risk Level Prediction")
plt.tight_layout()
plt.savefig(f"{VIZ_DIR}/07_confusion_matrix.png", dpi=140)
plt.close()

# --- Feature importance chart ---
importances = pd.Series(model.feature_importances_, index=FEATURE_COLS).sort_values()
fig, ax = plt.subplots(figsize=(7, 5))
ax.barh(importances.index, importances.values, color="#5C6BC0")
ax.set_title("Feature Importance - Risk Level Model")
ax.set_xlabel("Importance")
plt.tight_layout()
plt.savefig(f"{VIZ_DIR}/08_feature_importance.png", dpi=140)
plt.close()

# --- Save model artifacts ---
joblib.dump(model, f"{MODEL_DIR}/risk_model.pkl")
joblib.dump(le, f"{MODEL_DIR}/label_encoder.pkl")
print(f"\nModel saved -> {MODEL_DIR}/risk_model.pkl")

# --- Score the FULL dataset and export for Power BI ---
all_pred_encoded = model.predict(X)
all_pred_proba = model.predict_proba(X)
df["Predicted_Risk_Level"] = le.inverse_transform(all_pred_encoded)
df["Prediction_Confidence"] = all_pred_proba.max(axis=1).round(3)
df["Prediction_Match"] = np.where(df["Predicted_Risk_Level"] == df["Risk_Level"], "Match", "Mismatch")
df["Is_Test_Row"] = df.index.isin(idx_test)

export_cols = [
    "Login_ID", "User_ID", "Username", "Date", "Login_Time", "Login_Hour",
    "Day_Of_Week", "Month", "IP_Address", "Country", "City", "Device_Type",
    "Browser", "Operating_System", "Login_Status", "Failed_Attempts",
    "Session_Duration", "VPN_Used", "New_Device", "Geo_Distance",
    "Attack_Type", "Risk_Level", "Predicted_Risk_Level", "Prediction_Confidence",
    "Prediction_Match", "Suspicious", "Is_Odd_Hour", "Is_Test_Row",
]
df[export_cols].to_csv(FINAL_CSV, index=False)
print(f"Final Power BI-ready dataset saved -> {FINAL_CSV}")
print(f"Rows: {len(df)}")
