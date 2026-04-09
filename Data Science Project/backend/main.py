"""
main.py
-------
FastAPI application entry point.

Startup sequence (lifespan):
  1. Load CreditRiskPredictor  → model + preprocessor + threshold
  2. Load CreditRiskExplainer  → wraps predictor for explanations
  3. Register all routers
  4. Server ready

Run locally (from the project root):
    uvicorn backend.main:app --reload --port 8000
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.predictor import load_predictor
from backend.explainer import load_explainer
from backend import upload, predict, explain, demo


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load all ML artifacts once before the server accepts requests."""
    print("Loading credit risk model...")
    p = load_predictor()
    print(f"  Model loaded. Threshold: {p.threshold:.4f}")

    print("Loading explainer...")
    load_explainer(p)
    print("  Explainer ready.")

    print("Server ready.\n")
    yield


app = FastAPI(
    title="Credit Risk Assessment API",
    description=(
        "Interpretable ML pipeline for loan default prediction. "
        "Accepts uploaded loan documents, extracts features, "
        "predicts default probability, and generates SHAP/LIME explanations."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS — allow React frontend on localhost:5173 (Vite default) ───────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ────────────────────────────────────────────────────────────────────
app.include_router(upload.router,  prefix="/api", tags=["Documents"])
app.include_router(predict.router, prefix="/api", tags=["Prediction"])
app.include_router(explain.router, prefix="/api", tags=["Explanation"])
app.include_router(demo.router,    prefix="/api", tags=["Demo"])


@app.get("/", tags=["Health"])
def root():
    return {
        "status":  "running",
        "docs":    "/docs",
        "version": "1.0.0",
    }


@app.get("/health", tags=["Health"])
def health():
    import backend.predictor as pm
    import backend.explainer as em
    return {
        "model_loaded":     pm.predictor is not None,
        "explainer_loaded": em.explainer is not None,
    }
