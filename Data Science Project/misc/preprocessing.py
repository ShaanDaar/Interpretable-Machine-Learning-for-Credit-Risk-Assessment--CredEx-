import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
import xgboost as xgb
import joblib

# 1. Load your clean dataset
print("Loading data...")
df = pd.read_csv('Dataset\\lendingclub_100k_project_subset.csv')

# 2. Separate Features (X) and Target (y)
X = df.drop('loan_status', axis=1)
y = df['loan_status']

# 3. Train/Test Split (80% training, 20% testing)
# 'stratify=y' ensures the 50/50 split of defaults/paid is maintained in both sets
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 4. Define which columns get which preprocessing
categorical_cols = ['term', 'purpose', 'home_ownership', 'addr_state', 'emp_length']
numerical_cols = ['loan_amnt', 'annual_inc', 'dti', 'revol_util', 'total_acc', 'delinq_2yrs', 'inq_last_6mths']

# Create the transformers
numeric_transformer = StandardScaler()
categorical_transformer = OneHotEncoder(handle_unknown='ignore') # 'ignore' prevents crashing if the web app sees a new category

# Combine transformers into a single preprocessor
preprocessor = ColumnTransformer(
    transformers=[
        ('num', numeric_transformer, numerical_cols),
        ('cat', categorical_transformer, categorical_cols)
    ])

# 5. Build the final Pipeline (Preprocessor + XGBoost Model)
# Using standard hyperparameters suitable for tabular financial data
model_pipeline = Pipeline(steps=[
    ('preprocessor', preprocessor),
    ('classifier', xgb.XGBClassifier(
        n_estimators=100,
        learning_rate=0.1,
        max_depth=4,
        random_state=42,
        use_label_encoder=False,
        eval_metric='logloss'
    ))
])

# 6. Train the Model!
print("Training the XGBoost model...")
model_pipeline.fit(X_train, y_train)

# 7. Evaluate basic accuracy
accuracy = model_pipeline.score(X_test, y_test)
print(f"Model Accuracy on Test Set: {accuracy:.2%}")

# 8. Save the entire brain (pipeline) for the web application
joblib.dump(model_pipeline, 'credit_risk_pipeline.pkl')
print("Pipeline saved successfully as 'credit_risk_pipeline.pkl'")