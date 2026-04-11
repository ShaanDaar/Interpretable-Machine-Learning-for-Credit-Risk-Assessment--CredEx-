# Run this as a script: python Training/save_background.py
import joblib, json, numpy as np, pandas as pd

preproc    = joblib.load("Training/artifacts/preprocessor.pkl")
feat_names = json.load(open("Training/artifacts/feature_names.json"))["features"]

df = pd.read_csv("Dataset/lendingclub_100k_project_subset.csv")
for col in ["term","emp_length","home_ownership","purpose","addr_state"]:
    df[col] = df[col].astype(str).str.strip()
df["loan_to_income"]  = df["loan_amnt"] / (df["annual_inc"] + 1)
df["has_delinq"]      = (df["delinq_2yrs"] > 0).astype(int)
df["high_revol_util"] = (df["revol_util"] > 75).astype(int)
df["inq_pressure"]    = df["inq_last_6mths"] / (df["total_acc"] + 1)

X_bg = preproc.transform(df[feat_names].sample(500, random_state=42))
np.save("Training/artifacts/background_X.npy", X_bg)

# Add base_value to threshold.json
model    = joblib.load("Training/artifacts/model.pkl")
base_val = float(model.predict_proba(X_bg)[:,1].mean())
with open("Training/artifacts/threshold.json") as f:
    t = json.load(f)
t["base_value"] = base_val
with open("Training/artifacts/threshold.json", "w") as f:
    json.dump(t, f, indent=2)

print(f"Saved background_X.npy  base_value={base_val:.4f}")