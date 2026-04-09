from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
import joblib
import shap
import matplotlib
import matplotlib.pyplot as plt
import io
import base64

# Force matplotlib to run in headless mode (so it doesn't try to pop up windows on a server)
matplotlib.use('Agg')

# 1. Initialize the FastAPI app
app = FastAPI(
    title="Interpretable Credit Risk API",
    description="API for evaluating loan applications and generating SHAP explanations.",
    version="1.0.0"
)

# 2. Load the trained model into memory at startup
# (We do this globally so it doesn't reload the file on every single request)
print("Loading Machine Learning Pipeline...")
try:
    pipeline = joblib.load('credit_risk_pipeline.pkl')
    preprocessor = pipeline.named_steps['preprocessor']
    xgb_model = pipeline.named_steps['classifier']
    explainer = shap.TreeExplainer(xgb_model)
    print("Pipeline loaded successfully!")
except Exception as e:
    print(f"Error loading model: {e}")

# 3. Define the Data Schema using Pydantic
# This acts as a strict contract. If the frontend sends the wrong data type, the API rejects it.
class LoanApplication(BaseModel):
    loan_amnt: float
    term: str             # e.g., " 36 months"
    purpose: str          # e.g., "debt_consolidation"
    home_ownership: str   # e.g., "MORTGAGE", "RENT"
    annual_inc: float
    emp_length: str       # e.g., "10+ years"
    addr_state: str       # e.g., "CA", "NY"
    dti: float
    revol_util: float
    total_acc: float
    delinq_2yrs: float
    inq_last_6mths: float

# 4. Create the Prediction Endpoint
@app.post("/predict")
async def predict_risk(application: LoanApplication):
    try:
        # Step A: Convert the incoming JSON payload into a Pandas DataFrame
        input_data = pd.DataFrame([application.dict()])
        
        # Step B: Make the Prediction
        prediction = pipeline.predict(input_data)
        raw_probs = pipeline.predict_proba(input_data)
        probability_of_default = float(raw_probs) # Index 1 is the Default class
        
        is_high_risk = bool(prediction == 1)
        risk_label = "High Risk (Default)" if is_high_risk else "Low Risk (Fully Paid)"

        # Step C: Generate the SHAP Explanation
        applicant_transformed = preprocessor.transform(input_data)
        feature_names = list(preprocessor.get_feature_names_out())
        
        shap_values = explainer(applicant_transformed)
        shap_values.feature_names = feature_names

        # Step D: Plot the Waterfall chart and save it to an in-memory buffer
        plt.figure(figsize=(10, 6)) # Make it wide enough to prevent label chopping
        shap.plots.waterfall(shap_values, show=False)
        plt.tight_layout()
        
        # Save plot to bytes
        buf = io.BytesIO()
        plt.savefig(buf, format="png", bbox_inches='tight', dpi=150)
        plt.close()
        buf.seek(0)
        
        # Encode the image to Base64 so it can be sent over HTTP to React
        base64_encoded_image = base64.b64encode(buf.read()).decode("utf-8")
        
        # Step E: Return the final package to the frontend
        return {
            "status": "success",
            "prediction_label": risk_label,
            "probability_of_default": round(probability_of_default, 4),
            "shap_image_base64": base64_encoded_image
        }

    except Exception as e:
        # If anything goes wrong, return a clean error to the frontend
        raise HTTPException(status_code=500, detail=str(e))

# Health check endpoint
@app.get("/")
def read_root():
    return {"message": "Credit Risk API is up and running!"}