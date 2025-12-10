import pandas as pd

print("=" * 80)
print("ADD SECTOR TO FACTORS_CALCULATED.CSV")
print("=" * 80)

# GICS Sector code to name mapping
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

# Load factors_calculated (has factors, no sector)
print("\nLoading factors_calculated.csv...")
df_factors = pd.read_csv('../data/processed/factors_calculated.csv', parse_dates=['datadate'])
print(f"Loaded: {len(df_factors):,} rows, {df_factors['gvkey'].nunique():,} companies")

# Load raw WRDS data (has sector codes)
print("\nLoading factor_data.csv...")
df_wrds = pd.read_csv('factor_data.csv', parse_dates=['datadate'])
print(f"Loaded: {len(df_wrds):,} rows, {df_wrds['gvkey'].nunique():,} companies")

# Extract sector information
print("\nExtracting GICS sector codes...")
sector_data = df_wrds[['gvkey', 'gsector']].copy()

# Separate companies with vs without GICS codes
has_sector = sector_data['gsector'].notna()
no_sector = sector_data['gsector'].isna()

print(f"  Companies with GICS code: {sector_data[has_sector]['gvkey'].nunique():,}")
print(f"  Companies without GICS code: {sector_data[no_sector]['gvkey'].nunique():,} (likely funds/trusts)")

# Only keep companies with valid GICS codes
sector_data = sector_data[has_sector].copy()

# Convert numeric codes to readable names
sector_data['sector_name'] = sector_data['gsector'].map(GICS_SECTOR_MAP)

print(f"\nSector code distribution (operating companies only):")
for code, name in sorted(GICS_SECTOR_MAP.items()):
    count = (sector_data['gsector'] == code).sum()
    pct = count / len(sector_data) * 100 if len(sector_data) > 0 else 0
    print(f"  {code:4.0f} - {name:30s}: {count:8,} obs ({pct:4.1f}%)")

# Get most recent sector for each company
sector_map = sector_data.groupby('gvkey')['sector_name'].last()
print(f"\nCreated sector mapping for {len(sector_map):,} unique companies")

# Merge sector into factors_calculated
print(f"\nMerging sector into factors_calculated...")
df_with_sector = df_factors.copy()
df_with_sector['sector'] = df_with_sector['gvkey'].map(sector_map)

# Delete companies without sector (funds/trusts)
missing_sector = df_with_sector['sector'].isna().sum()
if missing_sector > 0:
    unique_missing = df_with_sector[df_with_sector['sector'].isna()]['gvkey'].nunique()
    rows_before = len(df_with_sector)
    
    print(f"\n🗑️  DELETING {unique_missing:,} companies without GICS sector (funds/trusts)")
    print(f"   Rows before: {rows_before:,}")
    
    # Delete rows without sector
    df_with_sector = df_with_sector[df_with_sector['sector'].notna()].copy()
    
    rows_after = len(df_with_sector)
    print(f"   Rows after: {rows_after:,}")
    print(f"   Deleted: {rows_before - rows_after:,} rows")

# Show final sector distribution (only operating companies remain)
print(f"\nFinal sector distribution (operating companies only):")
sector_counts = df_with_sector.groupby('sector')['gvkey'].nunique()
total_companies = sector_counts.sum()

for sector in sorted(GICS_SECTOR_MAP.values()):
    if sector in sector_counts.index:
        count = sector_counts[sector]
        pct = count / total_companies * 100
        print(f"  {sector:30s}: {count:5,} companies ({pct:5.1f}%)")

print(f"\n  {'TOTAL OPERATING COMPANIES':30s}: {total_companies:5,}")

# Save
output_file = '../data/processed/factors_calculated_with_sector.csv'
print(f"\nSaving to {output_file}...")
df_with_sector.to_csv(output_file, index=False)
print(f"✓ Saved {len(df_with_sector):,} rows")

print("\n" + "=" * 80)
print("SECTOR ADDED SUCCESSFULLY")
print("=" * 80)
print(f"\nColumns in output file:")
print(f"  Original columns: {len(df_factors.columns)}")
print(f"  Added 'sector' column")
print(f"  Total columns: {len(df_with_sector.columns)}")
print(f"\nNext: Run clean_data_unbiased.py")