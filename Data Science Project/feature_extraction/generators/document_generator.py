"""
document_generator.py
---------------------
Generates realistic fake PDF documents for three types:
  1. Loan Application Form
  2. Pay Stub (Salary Slip)
  3. Credit Bureau Report

HOW NAMING WORKS
----------------
A counter file (.run_counter.json) sits next to this script.
Every time generate_all_docs() is called, the counter increments.
Output files are named:

    generated_docs/
    └── run_001/
        ├── loan_application_run_001.pdf
        ├── pay_stub_run_001.pdf
        └── credit_bureau_run_001.pdf
    └── run_002/
        ├── loan_application_run_002.pdf
        ...

STANDALONE USAGE
----------------
    python document_generator.py                          # built-in sample
    python document_generator.py --csv data.csv --row 5  # from dataset
    python document_generator.py --out ./my_docs          # custom output dir
    python document_generator.py --reset-counter          # restart from 1

IMPORT USAGE
------------
    from generators.document_generator import generate_all_docs
    paths = generate_all_docs(features_dict, out_dir="./generated_docs")
"""

import os
import json
import random
import argparse
import datetime

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

W, H = letter  # 612 x 792 pts

_SCRIPT_DIR   = os.path.dirname(os.path.abspath(__file__))
_COUNTER_FILE = os.path.join(_SCRIPT_DIR, ".run_counter.json")


# ── Run counter ────────────────────────────────────────────────────────────────

def _read_counter() -> int:
    if os.path.exists(_COUNTER_FILE):
        with open(_COUNTER_FILE) as f:
            return json.load(f).get("run", 0)
    return 0

def _write_counter(n: int):
    with open(_COUNTER_FILE, "w") as f:
        json.dump({"run": n}, f)

def _next_run() -> int:
    n = _read_counter() + 1
    _write_counter(n)
    return n

def reset_counter():
    _write_counter(0)
    print("Run counter reset to 0.")


# ── PDF helpers ────────────────────────────────────────────────────────────────

def _new_canvas(path):
    c = canvas.Canvas(path, pagesize=letter)
    c.setTitle(os.path.basename(path))
    return c

def _header_bar(c, title, subtitle="", bar_color=(0.13, 0.29, 0.53)):
    c.setFillColorRGB(*bar_color)
    c.rect(0, H - 72, W, 72, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 18)
    c.drawString(40, H - 38, title)
    if subtitle:
        c.setFont("Helvetica", 10)
        c.drawString(40, H - 56, subtitle)

def _section_heading(c, text, y):
    c.setFillColorRGB(0.13, 0.29, 0.53)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(40, y, text)
    c.setStrokeColorRGB(0.13, 0.29, 0.53)
    c.setLineWidth(0.8)
    c.line(40, y - 4, W - 40, y - 4)
    c.setFillColorRGB(0, 0, 0)
    return y - 22

def _field(c, label, value, x, y, label_w=180):
    c.setFont("Helvetica-Bold", 9)
    c.setFillColorRGB(0.35, 0.35, 0.35)
    c.drawString(x, y, label)
    c.setFont("Helvetica", 10)
    c.setFillColorRGB(0, 0, 0)
    c.drawString(x + label_w, y, str(value))
    return y - 18

def _footer(c, run_no):
    c.setFillColorRGB(0.55, 0.55, 0.55)
    c.setFont("Helvetica", 8)
    now = datetime.datetime.now().strftime("%B %d, %Y  %H:%M")
    c.drawString(40, 24, f"Generated: {now}  |  Run #{run_no:03d}  |  CONFIDENTIAL")
    c.setStrokeColorRGB(0.75, 0.75, 0.75)
    c.line(40, 36, W - 40, 36)

def _box(c, x, y, w, h, fill=(0.95, 0.97, 1.0)):
    c.setFillColorRGB(*fill)
    c.setStrokeColorRGB(0.80, 0.85, 0.92)
    c.setLineWidth(0.5)
    c.roundRect(x, y, w, h, 4, fill=1, stroke=1)
    c.setFillColorRGB(0, 0, 0)


# ── 1. LOAN APPLICATION FORM ───────────────────────────────────────────────────

def generate_loan_application(features, applicant, out_path, run_no):
    c = _new_canvas(out_path)
    _header_bar(c, "MERIDIAN LENDING PARTNERS",
                "Personal Loan Application Form  |  Form LA-2024")
    y = H - 100
    ref = f"REF-{random.randint(100000, 999999)}"
    c.setFont("Helvetica", 9)
    c.setFillColorRGB(0.4, 0.4, 0.4)
    c.drawRightString(W - 40, H - 82, f"Application No: {ref}")
    c.drawRightString(W - 40, H - 94,
                      datetime.datetime.now().strftime("Date: %B %d, %Y"))

    y = _section_heading(c, "SECTION 1 — APPLICANT INFORMATION", y)
    _box(c, 36, y - 72, W - 72, 90)
    y = _field(c, "Full Name:",    applicant["name"],  48, y)
    y = _field(c, "Date of Birth:", applicant["dob"], 48, y)
    y = _field(c, "Email Address:", applicant["email"], 48, y)
    y = _field(c, "Phone Number:", applicant["phone"], 48, y)
    y -= 10

    y = _section_heading(c, "SECTION 2 — ADDRESS DETAILS", y)
    _box(c, 36, y - 54, W - 72, 72)
    y = _field(c, "Street Address:", applicant["address"], 48, y)
    y = _field(c, "City:",           applicant["city"],    48, y)
    y = _field(c, "State:",          features["addr_state"], 48, y)
    y = _field(c, "ZIP Code:",       applicant["zip_code"], 48, y)
    y -= 10

    y = _section_heading(c, "SECTION 3 — HOUSING INFORMATION", y)
    _box(c, 36, y - 36, W - 72, 54)
    y = _field(c, "Home Ownership:", features["home_ownership"], 48, y)
    monthly_rent = (f"${random.randint(800, 3500):,}/month"
                    if features["home_ownership"] == "RENT" else "N/A")
    y = _field(c, "Monthly Housing Payment:", monthly_rent, 48, y)
    y -= 10

    y = _section_heading(c, "SECTION 4 — LOAN REQUEST", y)
    _box(c, 36, y - 72, W - 72, 90)
    y = _field(c, "Loan Amount Requested:", f"${features['loan_amnt']:,.2f}", 48, y)
    y = _field(c, "Loan Term:",             features["term"],                 48, y)
    y = _field(c, "Purpose:",               features["purpose"],              48, y)
    y = _field(c, "Purpose Description:",
               features["purpose"].replace("_", " ").title(), 48, y)
    y -= 10

    y = _section_heading(c, "SECTION 5 — DECLARATIONS & SIGNATURE", y)
    for decl in [
        "I certify that all information provided is true and accurate.",
        "I authorize Meridian Lending Partners to obtain credit reports and verify employment.",
        "I understand that providing false information is grounds for immediate denial.",
    ]:
        c.setFont("Helvetica", 8.5)
        c.setFillColorRGB(0.2, 0.2, 0.2)
        c.drawString(48, y, f"• {decl}")
        y -= 14
    y -= 16
    c.setFont("Helvetica", 9)
    c.setFillColorRGB(0.3, 0.3, 0.3)
    c.drawString(48, y, "Applicant Signature: ________________________________")
    c.drawString(340, y, "Date: __________________")

    _footer(c, run_no)
    c.save()
    return out_path


# ── 2. PAY STUB ────────────────────────────────────────────────────────────────

def generate_pay_stub(features, applicant, out_path, run_no):
    c = _new_canvas(out_path)
    _header_bar(c, "EMPLOYEE PAY STATEMENT",
                "Meridian Corp  |  EIN: 87-XXXXXXX  |  Payroll Dept",
                bar_color=(0.09, 0.40, 0.25))
    y = H - 100

    biweekly         = features["annual_inc"] / 26
    federal_tax      = biweekly * 0.22
    state_tax        = biweekly * 0.05
    social_sec       = biweekly * 0.062
    medicare         = biweekly * 0.0145
    total_deductions = federal_tax + state_tax + social_sec + medicare
    net_pay          = biweekly - total_deductions
    monthly          = features["annual_inc"] / 12

    y = _section_heading(c, "EMPLOYEE INFORMATION", y)
    _box(c, 36, y - 90, W - 72, 108, fill=(0.95, 0.99, 0.96))
    left_x, right_x = 48, W // 2 + 10
    y0 = y
    _field(c, "Employee Name:",     applicant["name"],       left_x,  y0)
    _field(c, "Employee ID:",       applicant["emp_id"],     right_x, y0)
    _field(c, "Department:",        applicant["department"], left_x,  y0 - 18)
    _field(c, "Job Title:",         applicant["job_title"],  right_x, y0 - 18)
    _field(c, "Pay Period:",        applicant["pay_period"], left_x,  y0 - 36)
    _field(c, "Pay Date:",          applicant["pay_date"],   right_x, y0 - 36)
    _field(c, "Employment Length:", features["emp_length"],  left_x,  y0 - 54)
    _field(c, "Pay Frequency:",     "Bi-Weekly",             right_x, y0 - 54)
    _field(c, "Annual Gross Income:",
           f"${features['annual_inc']:,.2f}",                left_x,  y0 - 72)
    y = y0 - 108

    y = _section_heading(c, "EARNINGS THIS PERIOD", y)
    _box(c, 36, y - 90, W - 72, 108, fill=(0.95, 0.99, 0.96))
    c.setFillColorRGB(0.09, 0.40, 0.25)
    c.rect(36, y - 20, W - 72, 18, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 9)
    for txt, xp in [("Description", 48), ("Hours", 240), ("Rate", 330), ("Amount", 440)]:
        c.drawString(xp, y - 14, txt)
    c.setFillColorRGB(0, 0, 0)
    ry = y - 38
    for desc, hrs, rate, amt in [
        ("Regular Pay", "80.0", f"${biweekly/80:,.2f}/hr", f"${biweekly:,.2f}"),
        ("Overtime",    "0.0",  "-",                        "$0.00"),
    ]:
        c.setFont("Helvetica", 9)
        for val, xp in [(desc, 48), (hrs, 240), (rate, 330), (amt, 440)]:
            c.drawString(xp, ry, val)
        ry -= 16
    c.setFont("Helvetica-Bold", 10)
    c.drawString(330, ry, "Gross Pay:")
    c.drawString(440, ry, f"${biweekly:,.2f}")
    y = y - 108

    y = _section_heading(c, "DEDUCTIONS THIS PERIOD", y)
    _box(c, 36, y - 108, W - 72, 126, fill=(0.99, 0.96, 0.95))
    c.setFillColorRGB(0.55, 0.10, 0.10)
    c.rect(36, y - 20, W - 72, 18, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 9)
    for txt, xp in [("Deduction", 48), ("Rate", 300), ("Amount", 440)]:
        c.drawString(xp, y - 14, txt)
    c.setFillColorRGB(0, 0, 0)
    ry = y - 38
    for desc, rate, amt in [
        ("Federal Income Tax", "22.0%", f"${federal_tax:,.2f}"),
        ("State Income Tax",   "5.0%",  f"${state_tax:,.2f}"),
        ("Social Security",    "6.2%",  f"${social_sec:,.2f}"),
        ("Medicare",           "1.45%", f"${medicare:,.2f}"),
    ]:
        c.setFont("Helvetica", 9)
        c.drawString(48, ry, desc)
        c.drawString(300, ry, rate)
        c.drawString(440, ry, amt)
        ry -= 16
    c.setFont("Helvetica-Bold", 10)
    c.drawString(300, ry, "Total Deductions:")
    c.drawString(440, ry, f"${total_deductions:,.2f}")
    y = y - 126

    y -= 12
    c.setFillColorRGB(0.09, 0.40, 0.25)
    c.rect(36, y - 44, W - 72, 48, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(48, y - 16, "NET PAY THIS PERIOD")
    c.setFont("Helvetica-Bold", 18)
    c.drawRightString(W - 48, y - 20, f"${net_pay:,.2f}")
    c.setFont("Helvetica", 9)
    c.drawString(48, y - 32, f"YTD Gross: ${monthly * applicant['ytd_months']:,.2f}")
    y = y - 56

    _footer(c, run_no)
    c.save()
    return out_path


# ── 3. CREDIT BUREAU REPORT ────────────────────────────────────────────────────

def generate_credit_bureau(features, applicant, out_path, run_no):
    c = _new_canvas(out_path)
    _header_bar(c, "NATIONAL CREDIT BUREAU",
                "Consumer Credit Report  |  Equifax Reference Standard",
                bar_color=(0.45, 0.10, 0.10))
    y = H - 100
    c.setFont("Helvetica", 9)
    c.setFillColorRGB(0.4, 0.4, 0.4)
    report_no = f"CR-{random.randint(10000000, 99999999)}"
    c.drawRightString(W - 40, H - 82, f"Report No: {report_no}")
    c.drawRightString(W - 40, H - 94,
                      datetime.datetime.now().strftime("Report Date: %B %d, %Y"))

    y = _section_heading(c, "CONSUMER IDENTIFICATION", y)
    _box(c, 36, y - 72, W - 72, 90, fill=(0.99, 0.96, 0.96))
    y = _field(c, "Full Name:",    applicant["name"], 48, y)
    y = _field(c, "Address:",      applicant["address"] + ", " + applicant["city"], 48, y)
    y = _field(c, "SSN (last 4):", "XXX-XX-" + applicant["ssn4"], 48, y)
    y = _field(c, "Date of Birth:", applicant["dob"], 48, y)
    y -= 10

    y = _section_heading(c, "CREDIT SCORE SUMMARY", y)
    _box(c, 36, y - 36, W - 72, 54, fill=(0.99, 0.96, 0.96))
    score = applicant["credit_score"]
    band  = ("Excellent" if score >= 750 else "Good" if score >= 700
             else "Fair" if score >= 640 else "Poor")
    y = _field(c, "FICO Score:", f"{score}  ({band})", 48, y)
    y = _field(c, "Score Date:", datetime.datetime.now().strftime("%B %Y"), 48, y)
    y -= 10

    y = _section_heading(c, "KEY CREDIT METRICS", y)
    _box(c, 36, y - 108, W - 72, 126, fill=(0.99, 0.96, 0.96))
    y = _field(c, "Debt-to-Income Ratio:",           f"{features['dti']:.2f}%",          48, y)
    y = _field(c, "Revolving Utilization:",           f"{features['revol_util']:.1f}%",   48, y)
    y = _field(c, "Delinquencies (Past 2 Years):",   str(int(features['delinq_2yrs'])),  48, y)
    y = _field(c, "Credit Inquiries (Last 6 Months):", str(int(features['inq_last_6mths'])), 48, y)
    y = _field(c, "Total Credit Accounts:",           str(int(features['total_acc'])),   48, y)
    y -= 10

    y = _section_heading(c, "ACCOUNT SUMMARY", y)
    total      = int(features["total_acc"])
    open_acc   = random.randint(max(1, total - 8), total)
    closed_acc = total - open_acc
    derog      = int(features["delinq_2yrs"])
    _box(c, 36, y - 72, W - 72, 90, fill=(0.99, 0.96, 0.96))
    left_x, right_x = 48, W // 2 + 10
    y0 = y
    _field(c, "Total Accounts:",   str(total),      left_x,  y0)
    _field(c, "Derogatory Marks:", str(derog),      right_x, y0)
    _field(c, "Open Accounts:",    str(open_acc),   left_x,  y0 - 18)
    _field(c, "Closed Accounts:",  str(closed_acc), right_x, y0 - 18)
    _field(c, "Public Records:",   "0",             left_x,  y0 - 36)
    _field(c, "Collections:",      str(derog),      right_x, y0 - 36)
    y = y0 - 90

    y = _section_heading(c, "PAYMENT HISTORY NARRATIVE", y)
    _box(c, 36, y - 54, W - 72, 72, fill=(0.99, 0.96, 0.96))
    narrative = (
        "Consumer has maintained a clean payment history with no delinquencies "
        "recorded in the past 24 months. All accounts are reported current."
        if features["delinq_2yrs"] == 0 else
        f"Consumer has {int(features['delinq_2yrs'])} delinquency record(s) "
        "in the past 24 months. One or more accounts were reported 30+ days past due."
    )
    c.setFont("Helvetica", 9)
    c.setFillColorRGB(0.2, 0.2, 0.2)
    words = narrative.split()
    line, yl = "", y - 6
    for w in words:
        test = f"{line} {w}".strip()
        if c.stringWidth(test, "Helvetica", 9) > W - 110:
            c.drawString(48, yl, line)
            yl -= 13
            line = w
        else:
            line = test
    if line:
        c.drawString(48, yl, line)
    y = y - 72

    y -= 8
    c.setFont("Helvetica-Oblique", 7.5)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawString(40, y, ("This report is issued for credit evaluation purposes only. "
                         "Unauthorized use or disclosure is prohibited. "
                         "Fair Credit Reporting Act applies."))
    _footer(c, run_no)
    c.save()
    return out_path


# ── Applicant profile ──────────────────────────────────────────────────────────

def _build_applicant(features):
    first_names = ["James", "Maria", "David", "Sarah", "Michael",
                   "Emily", "Robert", "Jennifer", "William", "Linda"]
    last_names  = ["Anderson", "Martinez", "Johnson", "Williams",
                   "Brown", "Jones", "Garcia", "Miller", "Davis", "Wilson"]
    cities_by_state = {
        "CA": "Los Angeles", "NY": "New York",  "TX": "Houston",
        "FL": "Miami",       "IL": "Chicago",   "PA": "Philadelphia",
        "OH": "Columbus",    "GA": "Atlanta",   "NC": "Charlotte",
        "MI": "Detroit",     "NJ": "Newark",    "VA": "Richmond",
        "WA": "Seattle",     "AZ": "Phoenix",   "MA": "Boston",
        "MO": "Kansas City", "MD": "Baltimore", "NV": "Las Vegas",
        "IN": "Indianapolis","NM": "Albuquerque",
    }
    depts  = ["Operations", "Engineering", "Finance", "Sales",
              "Marketing", "Human Resources", "Technology", "Legal"]
    titles = ["Senior Analyst", "Manager", "Specialist", "Coordinator",
              "Engineer", "Consultant", "Director", "Associate"]

    state = features.get("addr_state", "CA")
    city  = cities_by_state.get(state, "Springfield")
    emp_len_str = str(features.get("emp_length", "5 years"))
    try:
        yrs = int(emp_len_str.replace("+", "").split()[0])
    except Exception:
        yrs = 3

    hire_date = datetime.date.today() - datetime.timedelta(days=yrs * 365)
    pay_date  = datetime.date.today().replace(day=15)

    return {
        "name":         f"{random.choice(first_names)} {random.choice(last_names)}",
        "dob":          f"{random.randint(1965,1995)}-{random.randint(1,12):02d}-{random.randint(1,28):02d}",
        "email":        f"applicant_{random.randint(1000,9999)}@email.com",
        "phone":        f"({random.randint(200,999)}) {random.randint(200,999)}-{random.randint(1000,9999)}",
        "address":      f"{random.randint(100,9999)} {random.choice(['Elm','Oak','Main','Cedar','Maple'])} St",
        "city":         city,
        "zip_code":     f"{random.randint(10000,99999)}",
        "emp_id":       f"EMP-{random.randint(10000,99999)}",
        "department":   random.choice(depts),
        "job_title":    random.choice(titles),
        "pay_period":   f"{hire_date.strftime('%b %d')} – {pay_date.strftime('%b %d, %Y')}",
        "pay_date":     pay_date.strftime("%B %d, %Y"),
        "ytd_months":   datetime.date.today().month,
        "credit_score": random.randint(580, 820),
        "ssn4":         f"{random.randint(1000,9999)}",
    }


# ── Master generator ───────────────────────────────────────────────────────────

def generate_all_docs(features: dict,
                      out_dir: str = "./generated_docs",
                      seed: int = None) -> dict:
    """
    Generate all 3 PDFs for one applicant, auto-numbered per run.

    Args:
        features : dict of the 12 LendingClub features (no loan_status)
        out_dir  : root output directory
        seed     : optional random seed

    Returns:
        dict with keys 'loan_application', 'pay_stub', 'credit_bureau'
        (file paths), plus 'run_no' and 'run_dir'.
    """
    run_no = _next_run()
    random.seed(seed if seed is not None else run_no)

    run_dir = os.path.join(out_dir, f"run_{run_no:03d}")
    os.makedirs(run_dir, exist_ok=True)

    features = dict(features)
    features["term"] = str(features.get("term", "36 months")).strip()

    applicant = _build_applicant(features)
    tag = f"run_{run_no:03d}"

    paths = {
        "loan_application": os.path.join(run_dir, f"loan_application_{tag}.pdf"),
        "pay_stub":         os.path.join(run_dir, f"pay_stub_{tag}.pdf"),
        "credit_bureau":    os.path.join(run_dir, f"credit_bureau_{tag}.pdf"),
        "run_no":           run_no,
        "run_dir":          run_dir,
    }

    generate_loan_application(features, applicant, paths["loan_application"], run_no)
    generate_pay_stub(features, applicant, paths["pay_stub"], run_no)
    generate_credit_bureau(features, applicant, paths["credit_bureau"], run_no)

    return paths


# ── Standalone entry point ─────────────────────────────────────────────────────

_PROFILES = {
    "low_risk": {
        "loan_amnt":      10000.0,
        "term":           "36 months",
        "emp_length":     "10+ years",
        "home_ownership": "MORTGAGE",
        "annual_inc":     150000.0,
        "purpose":        "home_improvement",
        "addr_state":     "WA",
        "dti":            8.5,
        "delinq_2yrs":    0.0,
        "inq_last_6mths": 0.0,
        "revol_util":     15.2,
        "total_acc":      24.0,
    },
    "medium_risk": {
        "loan_amnt":      25000.0,
        "term":           "60 months",
        "emp_length":     "4 years",
        "home_ownership": "RENT",
        "annual_inc":     85000.0,
        "purpose":        "debt_consolidation",
        "addr_state":     "TX",
        "dti":            18.5,
        "delinq_2yrs":    0.0,
        "inq_last_6mths": 1.0,
        "revol_util":     55.1,
        "total_acc":      15.0,
    },
    "high_risk": {
        "loan_amnt":      35000.0,
        "term":           "60 months",
        "emp_length":     "1 year",
        "home_ownership": "RENT",
        "annual_inc":     45000.0,
        "purpose":        "credit_card",
        "addr_state":     "FL",
        "dti":            34.2,
        "delinq_2yrs":    2.0,
        "inq_last_6mths": 5.0,
        "revol_util":     89.5,
        "total_acc":      8.0,
    }
}

def _load_from_csv(csv_path, row_idx):
    import pandas as pd
    df = pd.read_csv(csv_path)
    row = df.iloc[row_idx].to_dict()
    row.pop("loan_status", None)
    return row

def _generate_random_profile():
    # 50% chance of generating a statistically "healthy" profile
    is_healthy = random.random() < 0.5 
    
    return {
        "loan_amnt":      round(random.uniform(500, 25000) if is_healthy else random.uniform(15000, 40000), 2),
        "term":           "36 months" if is_healthy else random.choices(["36 months", "60 months"], weights=[0.85, 0.15])[0],
        "emp_length":     random.choice(["< 1 year", "1 year", "2 years", "3 years", "4 years", "5 years", "6 years", "7 years", "8 years", "9 years", "10+ years"]),
        "home_ownership": random.choice(["MORTGAGE", "OWN", "RENT"] if is_healthy else ["RENT", "OTHER"]),
        "annual_inc":     round(random.uniform(65000, 250000) if is_healthy else random.uniform(20000, 65000), 2),
        "purpose":        random.choice(["debt_consolidation", "credit_card", "home_improvement", "major_purchase", "small_business", "medical", "car", "house", "renewable_energy", "other"]),
        "addr_state":     random.choice(["CA", "NY", "FL", "TX", "WA", "IL", "PA", "OH", "GA", "NC"]),
        "dti":            round(random.uniform(5.0, 18.0) if is_healthy else random.uniform(22.0, 40.0), 2),
        "delinq_2yrs":    float(random.choices([0, 1], weights=[0.9, 0.1])[0] if is_healthy else random.randint(1, 5)),
        "inq_last_6mths": float(random.choices([0, 1], weights=[0.8, 0.2])[0] if is_healthy else random.randint(1, 5)),
        "revol_util":     round(random.uniform(5.0, 35.0) if is_healthy else random.uniform(65.0, 100.0), 2),
        "total_acc":      float(random.randint(15, 35) if is_healthy else random.randint(5, 15)),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate fake loan documents — auto-numbered per run."
    )
    parser.add_argument("--csv",  default=None,
                        help="Path to LendingClub CSV (omit to use built-in sample).")
    parser.add_argument("--row",  type=int, default=0,
                        help="Row index from CSV (default: 0).")
    parser.add_argument("--out",  default="./generated_docs",
                        help="Root output directory (default: ./generated_docs).")
    parser.add_argument("--profile", choices=["low_risk", "medium_risk", "high_risk", "random"], default="random",
                        help="Which risk profile to use if no CSV is provided (default: random).")
    parser.add_argument("--reset-counter", action="store_true",
                        help="Reset run counter to 0 then exit.")
    args = parser.parse_args()

    if args.reset_counter:
        reset_counter()
        raise SystemExit(0)

    if args.csv:
        features = _load_from_csv(args.csv, args.row)
        source   = f"CSV row {args.row}  ({args.csv})"
    else:
        if args.profile == "random":
            features = _generate_random_profile()
            source   = "truly random generated features"
        else:
            features = _PROFILES[args.profile]
            source   = f"built-in sample features ({args.profile})"

    print(f"\n  Source  : {source}")
    paths = generate_all_docs(features, out_dir=args.out)

    run_no  = paths["run_no"]
    run_dir = paths["run_dir"]
    print(f"  Run     : #{run_no:03d}")
    print(f"  Saved to: {run_dir}/\n")
    for key in ("loan_application", "pay_stub", "credit_bureau"):
        kb = os.path.getsize(paths[key]) / 1024
        print(f"    {os.path.basename(paths[key])}  ({kb:.1f} KB)")
    print(f"\n  Total runs so far: {run_no}")
    print(f"  Reset counter   : python document_generator.py --reset-counter\n")