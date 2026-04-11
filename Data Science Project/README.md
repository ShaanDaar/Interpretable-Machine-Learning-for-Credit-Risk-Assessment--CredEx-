# Credit Risk Assessment System

A full-stack, end-to-end Machine Learning web application designed to evaluate loan default risk with focus on performance, fairness, and explainability. This project incorporates synthetic data generation, interpretable ML modeling, explainable AI (XAI) outputs, and a modern web interface.

## Table of Contents
- [Architecture & Tech Stack](#architecture--tech-stack)
- [Project Structure](#project-structure)
- [Core Features](#core-features)
- [How to Run](#how-to-run)
- [Model Details](#model-details)

## Architecture & Tech Stack

- **Backend / API Server:** Python, FastAPI, SQLite (for history/auth)
- **Frontend / UI:** React, Vite, TailwindCSS
- **Machine Learning Engine:** Scikit-Learn (`HistGradientBoostingClassifier`)
- **Explainability (XAI):** SHAP (Shapley Additive exPlanations) & LIME (Local Interpretable Model-agnostic Explanations)
- **Feature Extraction & Data Gen:** Custom document generation pipeline based on realistic distributions.

## Project Structure

```
.
├── backend/                # FastAPI application backend (routes, predictors, explainers, auth)
├── credex-frontend/        # Main React frontend built with Vite and Tailwind
├── feature_extraction/     # Tools for parsing, generation, and engineering tabular features from docs
├── Training/               # Training pipeline scripts (train.py) and finalized model artifacts
├── Dataset/                # Source CSVs (e.g., LendingClub subset)
├── generated_docs/         # Output directory for synthetic, balanced credit documents
└── trained_models/         # Archive of older or alternative trained models
```

## Core Features

1. **Credit Risk Prediction Engine**
   - End-to-end model pipeline trained on a subset of LendingClub data.
   - Robust missing value handling, automated feature engineering, and tuned decision thresholds.
   
2. **Explainability & Transparency**
   - Incorporates SHAP & LIME to present non-contradictory local predictions.
   - Gives concise reasons *why* a particular loan instance was approved, flagged, or rejected.

3. **Data/Document Generation**
   - Generates diverse, realistic, and representative synthetic loan application documents.
   - Built to simulate real-world varied distributions to balance demographic and statistical biases.

4. **Web UI & User Experience**
   - Intuitive React frontend for uploading loan applications.
   - Interactive dashboard for visualizing predictive risk metrics and explanations.
   - Persisted history of loan analyses per authenticated user.

## How to Run

### 1. Model Training (Optional)
If you want to retrain the ML models from scratch using the LendingClub dataset:
```bash
python Training/train.py
```
This generates the model binaries, preprocessor endpoints, and threshold metrics in `Training/artifacts/`.

### 2. Backend Server
From the root directory of the project, run the FastAPI server:
```bash
uvicorn backend.main:app --reload --port 8000
```
*The server will load the trained `CreditRiskPredictor` and `CreditRiskExplainer` artifacts into memory upon startup.*

### 3. Frontend Application
Navigate into the `credex-frontend` directory and start the Vite dev server:
```bash
cd credex-frontend
npm install
npm run dev
```
The UI typically defaults to `http://localhost:5173`. 

## Model Details

* **Target:** `loan_status` (Likelihood of Default)
* **Primary Algorithm:** `HistGradientBoostingClassifier` (Fast, Handles Missing Values natively, Trees)
* **Baseline Algorithm:** `LogisticRegression`
* **Features Used:** 12 base variables (Loan Amount, Annual Income, DTI, Employment Length, etc.) + 4 engineered variables (e.g. Loan-to-Income, Delinquency Flag).
