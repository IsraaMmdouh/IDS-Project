"""
Train an attrition classification model on the IBM HR Analytics dataset.
Saves: model.pkl + feature_columns.pkl + encoders.pkl in ml_tool/artifacts/
"""

import os
import json
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, accuracy_score

# ---------- Paths ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "..", "data", "WA_Fn-UseC_-HR-Employee-Attrition.csv")
ARTIFACTS_DIR = os.path.join(BASE_DIR, "artifacts")
os.makedirs(ARTIFACTS_DIR, exist_ok=True)

# ---------- Load ----------
print("📥 Loading dataset...")
df = pd.read_csv(DATA_PATH)
print(f"   Shape: {df.shape}")

# ---------- Drop useless columns ----------
DROP_COLS = ["EmployeeCount", "EmployeeNumber", "Over18", "StandardHours"]
df = df.drop(columns=[c for c in DROP_COLS if c in df.columns], errors="ignore")

# ---------- Encode target ----------
df["Attrition"] = df["Attrition"].map({"Yes": 1, "No": 0})

# ---------- Encode categorical features ----------
cat_cols = df.select_dtypes(include="object").columns.tolist()
encoders = {}
for col in cat_cols:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col].astype(str))
    encoders[col] = le

# ---------- Split X / y ----------
X = df.drop(columns=["Attrition"])
y = df["Attrition"]
feature_columns = X.columns.tolist()

print(f"   Features: {len(feature_columns)}")
print(f"   Target distribution: {y.value_counts().to_dict()}")

# ---------- Train / test split ----------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ---------- Train model ----------
print("🤖 Training RandomForest...")
model = RandomForestClassifier(
    n_estimators=200,
    max_depth=12,
    min_samples_split=5,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1,
)
model.fit(X_train, y_train)

# ---------- Evaluate ----------
y_pred = model.predict(X_test)
print(f"\n✅ Accuracy: {accuracy_score(y_test, y_pred):.4f}")
print("\n📊 Classification Report:")
print(classification_report(y_test, y_pred, target_names=["No Attrition", "Attrition"]))

# ---------- Save artifacts ----------
joblib.dump(model, os.path.join(ARTIFACTS_DIR, "model.pkl"))
joblib.dump(feature_columns, os.path.join(ARTIFACTS_DIR, "feature_columns.pkl"))
joblib.dump(encoders, os.path.join(ARTIFACTS_DIR, "encoders.pkl"))

# ---------- Save default values (for missing features) ----------
defaults = X.median(numeric_only=True).to_dict()
with open(os.path.join(ARTIFACTS_DIR, "defaults.json"), "w") as f:
    json.dump({k: float(v) for k, v in defaults.items()}, f, indent=2)

print(f"\n💾 Artifacts saved to: {ARTIFACTS_DIR}")
print("   - model.pkl")
print("   - feature_columns.pkl")
print("   - encoders.pkl")
print("   - defaults.json")