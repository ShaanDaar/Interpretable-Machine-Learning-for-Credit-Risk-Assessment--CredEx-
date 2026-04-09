"""
feature_schema.py
-----------------
Single source of truth for all 13 LendingClub features.
Defines which document each feature lives in, its type, and validation rules.
"""

FEATURE_SCHEMA = {
    # ── Loan Application Form ─────────────────────────────────────────────────
    "loan_amnt": {
        "label":    "Loan Amount",
        "doc":      "loan_application",
        "dtype":    "float",
        "unit":     "USD",
        "min":      500,
        "max":      40000,
        "pattern":  r"Loan Amount Requested[:\s]*\$?([\d,]+(?:\.\d{2})?)",
    },
    "term": {
        "label":    "Loan Term",
        "doc":      "loan_application",
        "dtype":    "str",
        "choices":  ["36 months", "60 months"],
        "pattern":  r"Loan Term[:\s]*(36|60)\s*months",
    },
    "purpose": {
        "label":    "Loan Purpose",
        "doc":      "loan_application",
        "dtype":    "str",
        "choices":  [
            "debt_consolidation", "credit_card", "home_improvement",
            "major_purchase", "small_business", "medical",
            "car", "house", "renewable_energy", "other",
        ],
        "pattern":  r"Purpose[:\s]*([a-zA-Z _]+)",
    },
    "home_ownership": {
        "label":    "Home Ownership",
        "doc":      "loan_application",
        "dtype":    "str",
        "choices":  ["MORTGAGE", "RENT", "OWN", "OTHER", "NONE"],
        "pattern":  r"Home Ownership[:\s]*(MORTGAGE|RENT|OWN|OTHER|NONE|ANY)",
    },
    "addr_state": {
        "label":    "State",
        "doc":      "loan_application",
        "dtype":    "str",
        "pattern":  r"State[:\s]*([A-Z]{2})",
    },

    # ── Pay Stub ──────────────────────────────────────────────────────────────
    "annual_inc": {
        "label":    "Annual Income",
        "doc":      "pay_stub",
        "dtype":    "float",
        "unit":     "USD",
        "min":      750,
        "max":      6500000,
        "pattern":  r"Annual(?:\s+Gross)?\s+Income[:\s]*\$?([\d,]+(?:\.\d{2})?)",
    },
    "emp_length": {
        "label":    "Employment Length",
        "doc":      "pay_stub",
        "dtype":    "str",
        "choices":  [
            "< 1 year", "1 year", "2 years", "3 years", "4 years",
            "5 years", "6 years", "7 years", "8 years", "9 years", "10+ years",
        ],
        "pattern":  r"Employment Length[:\s]*([<\d+]+\s+years?)",
    },

    # ── Credit Bureau Report ──────────────────────────────────────────────────
    "dti": {
        "label":    "Debt-to-Income Ratio",
        "doc":      "credit_bureau",
        "dtype":    "float",
        "unit":     "%",
        "min":      0,
        "max":      100,
        "pattern":  r"Debt(?:-to|-To)-Income\s*(?:Ratio)?[:\s]*([\d]+\.[\d]+)%?",
    },
    "delinq_2yrs": {
        "label":    "Delinquencies (2 yrs)",
        "doc":      "credit_bureau",
        "dtype":    "float",
        "min":      0,
        "max":      30,
        "pattern":  r"Delinquencies\s*\(Past 2 Years\)[:\s]*(\d+)",
    },
    "inq_last_6mths": {
        "label":    "Credit Inquiries (6 mo)",
        "doc":      "credit_bureau",
        "dtype":    "float",
        "min":      0,
        "max":      33,
        "pattern":  r"Credit Inquiries\s*\(Last 6 Months\)[:\s]*(\d+)",
    },
    "revol_util": {
        "label":    "Revolving Utilization",
        "doc":      "credit_bureau",
        "dtype":    "float",
        "unit":     "%",
        "min":      0,
        "max":      200,
        "pattern":  r"Revolving\s+Utilization[:\s]*([\d]+\.?[\d]*)%?",
    },
    "total_acc": {
        "label":    "Total Accounts",
        "doc":      "credit_bureau",
        "dtype":    "float",
        "min":      2,
        "max":      200,
        "pattern":  r"Total\s+(?:Credit\s+)?Accounts[:\s]*(\d+)",
    },
}

# Documents and the features they own
DOCUMENT_FEATURES = {
    "loan_application": ["loan_amnt", "term", "purpose", "home_ownership", "addr_state"],
    "pay_stub":         ["annual_inc", "emp_length"],
    "credit_bureau":    ["dti", "delinq_2yrs", "inq_last_6mths", "revol_util", "total_acc"],
}

# loan_status is the target — never extracted from documents
TARGET_COLUMN = "loan_status"