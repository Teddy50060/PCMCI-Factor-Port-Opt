import pandas as pd
import numpy as np

print("=" * 80)
print("FIND UNMAPPED GICS SECTOR CODES")
print("=" * 80)

# Known GICS mapping
GICS_SECTOR_MAP = {
    10.0: 'Energy',
    15.0: 'Materials', 
    20.0: 'Industrials',
    25.0: 'Consumer Discretionary',
    30.0: 'Consumer Staples',
    35.0: 'Health Care',
    40.0: 'Financials',
    45.0: 'Information Technology',
    50.0: 'Communication Services',
    55.0: 'Utilities',
    60.0: 'Real Estate'
}

# Load WRDS data
print("\nLoading factor_data.csv...")
df = pd.read_csv('factor_data.csv')

# Check gsector column
print(f"\nAnalyzing 'gsector' column:")
print(f"  Total rows: {len(df):,}")
print(f"  Non-null gsector: {df['gsector'].notna().sum():,}")
print(f"  Null gsector: {df['gsector'].isna().sum():,}")

# Get unique sector codes
unique_codes = df['gsector'].dropna().unique()
print(f"\n  Unique sector codes found: {len(unique_codes)}")

print(f"\nAll unique gsector values:")
for code in sorted(unique_codes):
    count = (df['gsector'] == code).sum()
    mapped_name = GICS_SECTOR_MAP.get(code, '??? UNMAPPED')
    status = "✓" if code in GICS_SECTOR_MAP else "✗"
    print(f"  {status} {code:6.1f}: {count:8,} observations → {mapped_name}")

# Find unmapped codes
unmapped = [code for code in unique_codes if code not in GICS_SECTOR_MAP]

if unmapped:
    print(f"\n" + "=" * 80)
    print(f"UNMAPPED CODES NEED ATTENTION")
    print("=" * 80)
    
    for code in sorted(unmapped):
        count = (df['gsector'] == code).sum()
        companies = df[df['gsector'] == code]['gvkey'].nunique()
        
        # Show sample companies with this code
        sample = df[df['gsector'] == code][['gvkey', 'tic', 'conm', 'gsector']].drop_duplicates('gvkey').head(5)
        
        print(f"\nCode {code:.1f}:")
        print(f"  Observations: {count:,}")
        print(f"  Companies: {companies:,}")
        print(f"  Sample companies:")
        for _, row in sample.iterrows():
            print(f"    {row['tic']:6s} - {row['conm'][:40]}")
else:
    print(f"\n✓ All codes are mapped!")

# Check if NaN is the issue
nan_count = df['gsector'].isna().sum()
if nan_count > 0:
    companies_with_nan = df[df['gsector'].isna()]['gvkey'].nunique()
    print(f"\n" + "=" * 80)
    print(f"COMPANIES WITH NO SECTOR CODE")
    print("=" * 80)
    print(f"  Observations with NaN: {nan_count:,}")
    print(f"  Companies with NaN: {companies_with_nan:,}")
    
    # Sample companies with no sector
    sample_no_sector = df[df['gsector'].isna()][['gvkey', 'tic', 'conm']].drop_duplicates('gvkey').head(10)
    print(f"\n  Sample companies (first 10):")
    for _, row in sample_no_sector.iterrows():
        company_name = row['conm'][:40] if pd.notna(row['conm']) else 'N/A'
        print(f"    {row['tic']:6s} - {company_name}")

print("\n" + "=" * 80)
print("RECOMMENDATION")
print("=" * 80)

if len(unmapped) > 0:
    print(f"\n✗ Found {len(unmapped)} unmapped GICS codes")
    print(f"  → Need to add these codes to GICS_SECTOR_MAP")
elif nan_count > companies_with_nan * 10:  # If many observations but few companies
    print(f"\n⚠ {companies_with_nan:,} companies have no sector code in WRDS")
    print(f"  → These will be marked as 'Unknown' (acceptable)")
else:
    print(f"\n✓ All sector codes are properly mapped!")