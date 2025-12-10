import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

print("=" * 80)
print("PCMCI RESULTS ANALYSIS")
print("=" * 80)

# Load results
try:
    df = pd.read_csv('pcmci_results.csv')
    print(f"\nLoaded {len(df)} causal relationships")
except FileNotFoundError:
    print("\n✗ ERROR: pcmci_results.csv not found")
    print("Run run_pcmci_batch.py first")
    exit(1)

if len(df) == 0:
    print("\n✗ No causal relationships found")
    print("See recommendations in run_pcmci_batch.py output")
    exit(0)

# ============================================================================
# SUMMARY STATISTICS
# ============================================================================

print("\n" + "=" * 80)
print("SUMMARY STATISTICS")
print("=" * 80)

print(f"\nOverall:")
print(f"  Total stocks tested: 1,000")
print(f"  Stocks with causal factors: {df['gvkey'].nunique()} ({df['gvkey'].nunique()/1000*100:.1f}%)")
print(f"  Total causal links: {len(df)}")
print(f"  Average links per stock: {len(df)/df['gvkey'].nunique():.1f}")

print(f"\nCausal strength distribution:")
print(f"  Mean: {df['causal_strength'].mean():.3f}")
print(f"  Median: {df['causal_strength'].median():.3f}")
print(f"  Min: {df['causal_strength'].min():.3f}")
print(f"  Max: {df['causal_strength'].max():.3f}")

print(f"\nP-value distribution:")
print(f"  Mean: {df['p_value'].mean():.6f}")
print(f"  Median: {df['p_value'].median():.6f}")
print(f"  Max: {df['p_value'].max():.6f}")

# ============================================================================
# MOST COMMON CAUSAL FACTORS
# ============================================================================

print("\n" + "=" * 80)
print("MOST COMMON CAUSAL FACTORS")
print("=" * 80)

factor_counts = df['factor'].value_counts()
print("\nFactors that show causality (number of stocks):")
for i, (factor, count) in enumerate(factor_counts.items(), 1):
    pct = count / df['gvkey'].nunique() * 100
    avg_strength = df[df['factor'] == factor]['causal_strength'].mean()
    print(f"  {i:2d}. {factor:20s}: {count:4d} stocks ({pct:5.1f}%) | avg strength: {avg_strength:.3f}")

# ============================================================================
# LAG DISTRIBUTION
# ============================================================================

print("\n" + "=" * 80)
print("LAG DISTRIBUTION")
print("=" * 80)

lag_counts = df['lag'].value_counts().sort_index()
print("\nHow many quarters ahead do factors predict?")
for lag, count in lag_counts.items():
    pct = count / len(df) * 100
    print(f"  Lag {lag} quarter(s): {count:4d} ({pct:5.1f}%)")

# ============================================================================
# STRONGEST CAUSAL RELATIONSHIPS
# ============================================================================

print("\n" + "=" * 80)
print("STRONGEST CAUSAL RELATIONSHIPS")
print("=" * 80)

df_sorted = df.sort_values('causal_strength', ascending=False)
print("\nTop 20 strongest causal links:")
print(f"{'Ticker':<8} {'Factor':<20} {'Lag':<5} {'Strength':<10} {'P-value':<10}")
print("-" * 70)
for _, row in df_sorted.head(20).iterrows():
    print(f"{row['ticker']:<8} {row['factor']:<20} {row['lag']:<5} {row['causal_strength']:<10.4f} {row['p_value']:<10.6f}")

# ============================================================================
# FACTOR CATEGORIES
# ============================================================================

print("\n" + "=" * 80)
print("CAUSAL FACTORS BY CATEGORY")
print("=" * 80)

# Group factors by type
categories = {
    'Value': ['pb_ratio', 'bm_ratio', 'pe_ratio', 'ps_ratio'],
    'Profitability': ['roe', 'roa', 'gross_margin', 'operating_margin', 'net_margin'],
    'Investment': ['asset_growth', 'inventory_growth', 'capex_to_assets'],
    'Leverage': ['debt_to_equity', 'lt_debt_ratio'],
    'Quality': ['current_ratio', 'cash_to_assets', 'earnings_quality'],
    'Size': ['log_market_cap'],
    'Momentum': ['momentum_12m', 'momentum_6m']
}

print("\nWhich categories show most causality?")
for category, factors in categories.items():
    category_data = df[df['factor'].isin(factors)]
    if len(category_data) > 0:
        count = len(category_data)
        stocks = category_data['gvkey'].nunique()
        avg_strength = category_data['causal_strength'].mean()
        print(f"  {category:15s}: {count:4d} links, {stocks:4d} stocks, avg strength: {avg_strength:.3f}")

# ============================================================================
# STOCKS WITH MOST CAUSAL FACTORS
# ============================================================================

print("\n" + "=" * 80)
print("STOCKS WITH MOST CAUSAL FACTORS")
print("=" * 80)

stocks_factor_count = df.groupby(['gvkey', 'ticker']).size().sort_values(ascending=False)
print("\nTop 20 stocks by number of causal factors:")
for i, ((gvkey, ticker), count) in enumerate(stocks_factor_count.head(20).items(), 1):
    stock_factors = df[df['gvkey'] == gvkey]['factor'].unique()
    print(f"  {i:2d}. {ticker:6s}: {count:2d} causal links | factors: {', '.join(stock_factors[:3])}...")

# ============================================================================
# SAVE SUMMARY
# ============================================================================

summary_file = 'pcmci_summary.txt'
with open(summary_file, 'w') as f:
    f.write("PCMCI CAUSALITY ANALYSIS SUMMARY\n")
    f.write("=" * 80 + "\n\n")
    f.write(f"Stocks with causal factors: {df['gvkey'].nunique()} / 1,000 ({df['gvkey'].nunique()/1000*100:.1f}%)\n")
    f.write(f"Total causal links found: {len(df)}\n")
    f.write(f"Average causal strength: {df['causal_strength'].mean():.3f}\n\n")
    f.write("Top 10 most common factors:\n")
    for i, (factor, count) in enumerate(factor_counts.head(10).items(), 1):
        f.write(f"  {i}. {factor}: {count} stocks\n")

print(f"\n✓ Saved summary to {summary_file}")

print("\n" + "=" * 80)
print("ANALYSIS COMPLETE")
print("=" * 80)
print("\nKey findings:")
if df['gvkey'].nunique() / 1000 > 0.2:
    print("  ✓ GOOD: >20% of stocks show causal relationships")
elif df['gvkey'].nunique() / 1000 > 0.1:
    print("  ✓ MODERATE: 10-20% of stocks show causal relationships")
else:
    print("  ⚠ LOW: <10% of stocks show causal relationships")
    print("    This validates market efficiency hypothesis")

if df['causal_strength'].mean() > 0.3:
    print("  ✓ Causal strengths are economically meaningful (>0.3)")
elif df['causal_strength'].mean() > 0.15:
    print("  ⚠ Causal strengths are weak but present (0.15-0.3)")
else:
    print("  ⚠ Causal strengths are very weak (<0.15)")

print("\nNext step: Build portfolios based on causal factors")