import pandas as pd

print("=" * 80)
print("INSPECT SECTOR COLUMNS IN factor_data.csv")
print("=" * 80)

# Load raw data
df = pd.read_csv('factor_data.csv', nrows=10000)  # Just first 10k rows for speed
print(f"Loaded {len(df):,} rows (sample)")

# Find sector-related columns
sector_cols = ['gsector', 'gind', 'gsubind', 'sic']
print(f"\nLooking for columns: {sector_cols}")

for col in sector_cols:
    if col in df.columns:
        print(f"\n{'=' * 80}")
        print(f"COLUMN: {col}")
        print(f"{'=' * 80}")
        
        print(f"\nData type: {df[col].dtype}")
        print(f"Non-null count: {df[col].notna().sum():,} / {len(df):,}")
        print(f"Unique values: {df[col].nunique()}")
        
        print(f"\nFirst 20 values:")
        print(df[col].head(20))
        
        print(f"\nValue counts (top 10):")
        print(df[col].value_counts().head(10))
        
        print(f"\nSample rows with this column:")
        print(df[['gvkey', 'tic', 'datadate', col]].dropna(subset=[col]).head(10))
    else:
        print(f"\n✗ {col} NOT FOUND in columns")

print("\n" + "=" * 80)
print("AVAILABLE COLUMNS (first 50):")
print("=" * 80)
print(df.columns[:50].tolist())