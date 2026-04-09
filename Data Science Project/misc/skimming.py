import pandas as pd

# 1. Define the exact columns we want to keep
# We only load these specific 13 columns (12 features + 1 target) to save RAM
columns_to_keep = [
    'loan_amnt', 'term', 'purpose', 'home_ownership', 
    'annual_inc', 'emp_length', 'addr_state', 'dti', 
    'revol_util', 'total_acc', 'delinq_2yrs', 'inq_last_6mths',
    'loan_status' 
]

print("Loading specific columns from the Accepted dataset. This may take a minute...")

# 2. Use 'usecols' to prevent loading the other ~140 useless columns into memory
# Adjust the filename if yours is slightly different
df = pd.read_csv('Dataset\\accepted_2007_to_2018q4.csv\\accepted_2007_to_2018Q4.csv', usecols=columns_to_keep, low_memory=False)

print(f"Initial data loaded! Shape: {df.shape}")

# 3. Clean the Target Variable
# Filter for only definitively finished loans
df = df[df['loan_status'].isin(['Fully Paid', 'Charged Off'])]

# Map to binary (0 = Good Loan, 1 = Default)
df['loan_status'] = df['loan_status'].map({'Fully Paid': 0, 'Charged Off': 1})

# 4. Handle Missing Values
# Drop rows that are missing any of our 12 crucial features
df = df.dropna()

print("Balancing and sampling 10,000 rows...")

# 5. Isolate the classes for a balanced 50/50 split
df_fully_paid = df[df['loan_status'] == 0]
df_charged_off = df[df['loan_status'] == 1]

# Randomly sample 5,000 from each
sample_fully_paid = df_fully_paid.sample(n=50000, random_state=42)
sample_charged_off = df_charged_off.sample(n=50000, random_state=42)

# Combine and shuffle
final_df = pd.concat([sample_fully_paid, sample_charged_off])
final_df = final_df.sample(frac=1, random_state=42).reset_index(drop=True)

# 6. Save the final lightweight dataset
output_filename = 'lendingclub_100k_project_subset.csv'
final_df.to_csv(output_filename, index=False)

print(f"Success! Balanced dataset saved as {output_filename}")
print(f"Final Shape: {final_df.shape}")