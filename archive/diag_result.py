import pandas as pd

print("=" * 80)
print("DIAGNOSE PCMCI RESULTS")
print("=" * 80)

# Load results
df = pd.read_csv('pcmci_results.csv')

print(f"\nTotal rows: {len(df):,}")
print(f"Unique stocks: {df['gvkey'].nunique()}")
print(f"Unique factors: {df['factor'].nunique()}")

# Check p-value distribution
print("\n" + "=" * 80)
print("P-VALUE DISTRIBUTION")
print("=" * 80)

for threshold in [0.001, 0.01, 0.05, 0.10, 0.50]:
    count = (df['p_value'] < threshold).sum()
    pct = count / len(df) * 100
    print(f"p < {threshold:5.3f}: {count:7,} / {len(df):,} ({pct:5.1f}%)")

# Check if all p-values are being saved (not filtered)
print(f"\n" + "=" * 80)
print("SAMPLE OF RESULTS")
print("=" * 80)

print("\nFirst 20 rows:")
print(df[['ticker', 'factor', 'lag', 'causal_strength', 'p_value', 'significant_05']].head(20))

print("\nP-value statistics:")
print(f"  Min: {df['p_value'].min():.6f}")
print(f"  Max: {df['p_value'].max():.6f}")
print(f"  Mean: {df['p_value'].mean():.6f}")
print(f"  Median: {df['p_value'].median():.6f}")

# Check causal strength
print("\nCausal strength statistics:")
print(f"  Mean |strength|: {df['causal_strength'].abs().mean():.6f}")
print(f"  Median |strength|: {df['causal_strength'].abs().median():.6f}")

# Count by significance
print("\n" + "=" * 80)
print("SIGNIFICANCE FLAGS")
print("=" * 80)

print(f"significant_01 = True: {df['significant_01'].sum():,} ({df['significant_01'].sum()/len(df)*100:.1f}%)")
print(f"significant_05 = True: {df['significant_05'].sum():,} ({df['significant_05'].sum()/len(df)*100:.1f}%)")
print(f"significant_10 = True: {df['significant_10'].sum():,} ({df['significant_10'].sum()/len(df)*100:.1f}%)")

# Check factor distribution for ONE stock
print("\n" + "=" * 80)
print("SINGLE STOCK EXAMPLE")
print("=" * 80)

first_stock = df['gvkey'].iloc[0]
stock_df = df[df['gvkey'] == first_stock]
print(f"\nStock: {stock_df['ticker'].iloc[0]}")
print(f"Total tests: {len(stock_df)}")
print(f"Significant at p<0.05: {stock_df['significant_05'].sum()}")

print("\nAll results for this stock:")
print(stock_df[['factor', 'lag', 'causal_strength', 'p_value', 'significant_05']])

print("\n" + "=" * 80)
print("DIAGNOSIS")
print("=" * 80)

# The issue
tests_per_stock = len(df) / df['gvkey'].nunique()
print(f"\nTests per stock: {tests_per_stock:.1f}")
print(f"Expected: 20 factors × 4 lags = 80 tests per stock")

if tests_per_stock == 80:
    print("✓ Correct: Testing all factors")
else:
    print(f"✗ Wrong: Should be 80, got {tests_per_stock:.1f}")

# Check if results are filtered or not
all_saved = len(df)
stocks = df['gvkey'].nunique()
expected_if_all = stocks * 20 * 4  # 20 factors, 4 lags

print(f"\nExpected if saving ALL results: {expected_if_all:,}")
print(f"Actual rows saved: {all_saved:,}")

if all_saved == expected_if_all:
    print("✓ Saving ALL results (good for analysis)")
else:
    print(f"⚠ Filtered: {expected_if_all - all_saved:,} results not saved")

print("\n" + "=" * 80)