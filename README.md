# Causal Factor Investing with PCMCI

Testing quarterly fundamental factors for causal relationships with stock returns.

## Pipeline

```bash
cd data_prepare

# Run all steps
python calculate_factors.py          # Step 1: Calculate 22 factors
python add_sector.py                 # Step 2: Add GICS sectors
python clean_data_smart.py           # Step 3: Smart cleaning
python filter_final_top1000.py       # Step 4: Filter top 1000
python run_pcmci_batch.py            # Step 5: PCMCI causality test
```

## Results

- **4,232 significant causal relationships** (p<0.05)
- **641 stocks** with causality
- **Momentum fixed:** No overlap with quarterly_return
- **Top factors:** ROA, ROE, P/S ratio, P/B ratio, margins

## Directory Structure

```
data/raw/           - Original WRDS data
data/processed/     - Cleaned data with factors
data/results/       - PCMCI outputs
data_prepare/       - Pipeline scripts
analysis/           - Analysis scripts
archive/            - Old test files
```

## Dependencies

```bash
pip install pandas numpy tigramite matplotlib
```
