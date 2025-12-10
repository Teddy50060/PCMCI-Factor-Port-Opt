import pandas as pd
import numpy as np

# ============================================================================
# CONFIGURATION
# ============================================================================

INPUT_FILE = "/Users/chakattraisookkongwaree/Documents/pcmci-portopt/data/factor_data.csv"
OUTPUT_FILE = "wrds_clean.csv"
CHUNK_SIZE = 50000

# Date range (to match your daily data)
START_DATE = "2015-01-01"
END_DATE = "2024-12-31"

# Columns we actually need (based on what I saw in your file)
COLUMNS_TO_KEEP = [
    # Identifiers
    'gvkey', 'datadate', 'tic',
    
    # Balance Sheet (quarterly - 'q' suffix)
    'ceqq',         # Common Equity
    'atq',          # Assets Total
    'ltq',          # Liabilities Total
    'lctq',         # Liabilities Current
    'actq',         # Assets Current
    'dlttq',        # Debt Long-term
    'invtq',        # Inventories
    'rectq',        # Receivables
    'cheq',         # Cash
    
    # Income Statement (quarterly)
    'ibq',          # Net Income
    'saleq',        # Sales/Revenue
    'cogsq',        # Cost of Goods Sold
    'oiadpq',       # Operating Income After Depreciation
    'revtq',        # Revenue Total
    'xsgaq',        # SG&A Expense
    
    # Market Data (quarterly)
    'prccq',        # Price Close Quarter
    'cshoq',        # Shares Outstanding
    'mkvaltq',      # Market Value
    
    # Cash Flow (yearly - 'y' suffix, will forward-fill)
    'oancfy',       # Operating CF
    'capxy',        # CapEx
]

# ============================================================================
# PROCESS DATA
# ============================================================================

print("=" * 80)
print("EXTRACTING RELEVANT COLUMNS FROM WRDS DATA")
print("=" * 80)

chunks = []
total_rows = 0

print(f"\nReading {INPUT_FILE} in chunks of {CHUNK_SIZE:,} rows...")
print(f"Filtering date range: {START_DATE} to {END_DATE}")

for i, chunk in enumerate(pd.read_csv(INPUT_FILE, chunksize=CHUNK_SIZE, low_memory=False)):
    
    # Select only columns we need
    chunk = chunk[COLUMNS_TO_KEEP]
    
    # Convert datadate to datetime
    chunk['datadate'] = pd.to_datetime(chunk['datadate'])
    
    # Filter by date range
    chunk = chunk[(chunk['datadate'] >= START_DATE) & (chunk['datadate'] <= END_DATE)]
    
    # Drop rows where ALL data columns are NaN (keep if at least one value exists)
    data_cols = [c for c in chunk.columns if c not in ['gvkey', 'datadate', 'tic']]
    chunk = chunk.dropna(subset=data_cols, how='all')
    
    if len(chunk) > 0:
        chunks.append(chunk)
        total_rows += len(chunk)
    
    if (i + 1) % 10 == 0:
        print(f"  Processed {(i+1) * CHUNK_SIZE:,} rows | Kept {total_rows:,} rows")

print(f"\nTotal rows kept: {total_rows:,}")

# Combine all chunks
print("\nCombining chunks...")
df = pd.concat(chunks, ignore_index=True)

# Sort by company and date
df = df.sort_values(['gvkey', 'datadate'])

print(f"\nFinal shape: {df.shape}")
print(f"Date range: {df['datadate'].min()} to {df['datadate'].max()}")
print(f"Unique companies: {df['gvkey'].nunique()}")
print(f"Unique dates: {df['datadate'].nunique()}")

# Save
print(f"\nSaving to {OUTPUT_FILE}...")
df.to_csv(OUTPUT_FILE, index=False)

print("\n" + "=" * 80)
print("DONE")
print("=" * 80)
print(f"\nExtracted {len(COLUMNS_TO_KEEP)} columns from 679 total columns")
print(f"Saved {total_rows:,} rows to {OUTPUT_FILE}")