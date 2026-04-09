import pandas as pd
import joblib
import shap
import matplotlib.pyplot as plt

# 1. Load your saved pipeline and dataset
print("Loading model and data...")
pipeline = joblib.load('credit_risk_pipeline.pkl')
df = pd.read_csv('Dataset\\lendingclub_100k_project_subset.csv')
X = df.drop('loan_status', axis=1)
y = df['loan_status']

# 2. Pick a single loan applicant to explain
applicant_index = 0
applicant_data = X.iloc[[applicant_index]]
actual_outcome = y.iloc[applicant_index]

# 3. Get the prediction
prediction = pipeline.predict(applicant_data)

# --- THE BULLETPROOF PROBABILITY EXTRACTION ---
# Step A: Get the raw nested array from the model (e.g., [[0.25, 0.75]])
raw_probs = pipeline.predict_proba(applicant_data)

# Step B: Check class ordering to be sure index 1 = Default
print(f"Model class order: {pipeline.classes_}")

# Step C: Isolate the exact decimal for "Default" (first row, second class)
isolated_decimal = raw_probs[0, 1]  # [0] = first applicant, [1] = probability of class 1 (Default)

# Step D: Convert that clean decimal into a Python float
prediction_proba = float(isolated_decimal)
# ----------------------------------------------

print("-" * 30)
print(f"Model Predicted: {'Default (High Risk)' if prediction[0] == 1 else 'Fully Paid (Low Risk)'}")
print(f"Probability of Default: {prediction_proba:.2%}")
print(f"Actual Real-World Outcome: {'Default' if actual_outcome == 1 else 'Fully Paid'}")
print("-" * 30)

# 4. Generate the SHAP Explanation
print("Generating SHAP explanation...")
preprocessor = pipeline.named_steps['preprocessor']
xgb_model = pipeline.named_steps['classifier']

# Transform the data and get feature names
applicant_transformed = preprocessor.transform(applicant_data)
feature_names = preprocessor.get_feature_names_out()

# Initialize SHAP
explainer = shap.TreeExplainer(xgb_model)
shap_values = explainer(applicant_transformed)
shap_values.feature_names = list(feature_names)

# 5. Visualize it!
print("Plotting SHAP waterfall chart...")
shap.plots.waterfall(shap_values[0])  # [0] = first (and only) applicant
plt.tight_layout()
plt.show()