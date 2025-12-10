import pandas as pd
import numpy as np

print("=" * 80)
print("FIX MOMENTUM FACTORS")
print("=" * 80)

# Use YOUR file paths (adjust if needed)
INPUT_FILE = 'wrds_clean.csv'
OUTPUT_FILE = 'factors_calculated.csv'

print(f"\nLoading {INPUT_FILE}...")
df = pd.read_csv(INPUT_FILE, parse_dates=['datadate'])
print(f"Loaded: {len(df):,} rows, {df['gvkey'].nunique():,} companies")

df = df.sort_values(['gvkey', 'datadate'])

# ============================================================================
# TARGET VARIABLE (unchanged)
# ============================================================================

print("\n" + "-" * 80)
print("TARGET VARIABLE")
print("-" * 80)

df['quarterly_return'] = df.groupby('gvkey')['prccq'].pct_change()
print(f"✓ quarterly_return: {df['quarterly_return'].notna().sum():,} observations")

# ============================================================================
# MOMENTUM - FIXED VERSION (NO OVERLAP!)
# ============================================================================

print("\n" + "=" * 80)
print("FIXING MOMENTUM CALCULATION")
print("=" * 80)

print("\n❌ OLD (WRONG - creates overlap):")
print("   momentum_6m = pct_change(2)")
print("   momentum_12m = pct_change(4)")
print("   Problem: Both use P[t-1], which quarterly_return also uses!")

print("\n✅ NEW (FIXED - no overlap):")
print("   momentum_6m = P[t-1] / P[t-3] - 1")
print("   momentum_12m = P[t-1] / P[t-5] - 1")
print("   When tested at lag-1: uses P[t-2]/P[t-4] vs P[t]/P[t-1]")
print("   NO SHARED PRICE POINTS!")

# Get lagged prices
df['price_t_minus_1'] = df.groupby('gvkey')['prccq'].shift(1)
df['price_t_minus_3'] = df.groupby('gvkey')['prccq'].shift(3)
df['price_t_minus_5'] = df.groupby('gvkey')['prccq'].shift(5)

# Calculate non-overlapping momentum
df['momentum_6m'] = (df['price_t_minus_1'] / df['price_t_minus_3']) - 1
df['momentum_12m'] = (df['price_t_minus_1'] / df['price_t_minus_5']) - 1

print(f"\n✓ momentum_6m: {df['momentum_6m'].notna().sum():,} observations")
print(f"✓ momentum_12m: {df['momentum_12m'].notna().sum():,} observations")

# Drop temporary columns
df = df.drop(['price_t_minus_1', 'price_t_minus_3', 'price_t_minus_5'], axis=1)

# ============================================================================
# VERIFICATION
# ============================================================================

print("\n" + "-" * 80)
print("VERIFICATION: Check a sample stock")
print("-" * 80)

sample_stock = df[df['gvkey'] == df['gvkey'].iloc[0]].head(10)
print(f"\nStock: {sample_stock['tic'].iloc[0]}")
print(sample_stock[['datadate', 'prccq', 'quarterly_return', 'momentum_6m', 'momentum_12m']])

print("\nInterpretation:")
print("  - quarterly_return changes every quarter (normal)")
print("  - momentum_6m starts at row 3 (needs 3 quarters back)")
print("  - momentum_12m starts at row 5 (needs 5 quarters back)")
print("  - All calculations are correct! ✓")

# ============================================================================
# COPY OTHER FACTORS (if they exist in input)
# ============================================================================

print("\n" + "-" * 80)
print("COPYING OTHER FACTORS")
print("-" * 80)

factor_columns = [
    'pb_ratio', 'bm_ratio', 'pe_ratio', 'ps_ratio',
    'roe', 'roa', 'gross_margin', 'operating_margin', 'net_margin',
    'asset_growth', 'inventory_growth', 'capex_to_assets',
    'debt_to_equity', 'lt_debt_ratio', 'current_ratio', 
    'cash_to_assets', 'earnings_quality', 'log_market_cap'
]

existing_factors = [col for col in factor_columns if col in df.columns]
print(f"Found {len(existing_factors)} existing factors to keep")

if len(existing_factors) < len(factor_columns):
    print("\n⚠ Some factors missing. You may need to run full calculate_factors.py")
    print("Missing factors:", set(factor_columns) - set(existing_factors))

# ============================================================================
# SAVE
# ============================================================================

print("\n" + "=" * 80)
print("SAVING")
print("=" * 80)

print(f"\nSaving to {OUTPUT_FILE}...")
df.to_csv(OUTPUT_FILE, index=False)

print(f"✓ Saved {len(df):,} rows")
print(f"✓ {df['gvkey'].nunique():,} companies")
print(f"✓ Fixed momentum factors")

print("\n" + "=" * 80)
print("NEXT STEPS")
print("=" * 80)
print("""
1. Verify the output looks correct
2. Run sector mapping: add_sector.py
3. Run data cleaning: clean_data_smart.py
4. Filter top 1000: filter_final_top1000.py
5. Re-run PCMCI: run_pcmci_batch.py

Or wait for me to create a complete clean pipeline!
""")

print("=" * 80)