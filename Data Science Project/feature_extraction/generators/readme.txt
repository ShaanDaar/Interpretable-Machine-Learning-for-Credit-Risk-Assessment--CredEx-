# Quickest — uses built-in sample features
python document_generator.py

# From your dataset (specify any row)
python document_generator.py --csv lendingclub_100k_project_subset.csv --row 5

# Custom output folder
python feature_extraction\generators\document_generator.py --csv Dataset\lendingclub_100k_project_subset.csv --out feature_extraction\Documents

# Start numbering from 1 again
python document_generator.py --reset-counter