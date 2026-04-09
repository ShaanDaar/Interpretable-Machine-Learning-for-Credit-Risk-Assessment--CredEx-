# In code — pass save=True
result = FullPipelineExtractor().extract(paths, save=True, out_dir="./extracted_features")

# From the terminal
python feature_extraction\extractors\feature_extractor.py \
>>     --loan  feature_extraction\Documents\run_001\loan_application_run_001.pdf \
>>     --stub  feature_extraction\Documents\run_001\pay_stub_run_001.pdf \
>>     --bureau feature_extraction\Documents\run_001\credit_bureau_run_001.pdf \
>>     --out   feature_extraction\extracted_features