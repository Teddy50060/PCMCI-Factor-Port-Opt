import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

print("=" * 80)
print("PCMCI RESULTS ANALYSIS - P-VALUES & CAUSAL STRENGTH")
print("=" * 80)

# Load results
df = pd.read_csv('pcmci_results.csv')
print(f"\nTotal causal tests: {len(df):,}")
print(f"Unique stocks: {df['gvkey'].nunique():,}")
print(f"Unique factors: {df['factor'].nunique()}")

# ============================================================================
# P-VALUE DISTRIBUTION
# ============================================================================

print("\n" + "=" * 80)
print("P-VALUE DISTRIBUTION")
print("=" * 80)

print("\nSignificance by threshold:")
for threshold in [0.001, 0.01, 0.05, 0.10, 0.20]:
    count = (df['p_value'] < threshold).sum()
    pct = count / len(df) * 100
    print(f"  p < {threshold:5.3f}: {count:6,} relationships ({pct:5.2f}%)")

# P-value histogram
plt.figure(figsize=(12, 5))

plt.subplot(1, 2, 1)
plt.hist(df['p_value'], bins=50, edgecolor='black', alpha=0.7)
plt.axvline(0.01, color='red', linestyle='--', label='p=0.01')
plt.axvline(0.05, color='orange', linestyle='--', label='p=0.05')
plt.axvline(0.10, color='yellow', linestyle='--', label='p=0.10')
plt.xlabel('P-value')
plt.ylabel('Count')
plt.title('P-value Distribution (All Tests)')
plt.legend()
plt.grid(True, alpha=0.3)

plt.subplot(1, 2, 2)
plt.hist(df[df['p_value'] < 0.20]['p_value'], bins=50, edgecolor='black', alpha=0.7)
plt.axvline(0.01, color='red', linestyle='--', label='p=0.01')
plt.axvline(0.05, color='orange', linestyle='--', label='p=0.05')
plt.axvline(0.10, color='yellow', linestyle='--', label='p=0.10')
plt.xlabel('P-value')
plt.ylabel('Count')
plt.title('P-value Distribution (p < 0.20)')
plt.legend()
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('pvalue_distribution.png', dpi=150)
print("\n✓ Saved plot: pvalue_distribution.png")

# ============================================================================
# CAUSAL STRENGTH ANALYSIS
# ============================================================================

print("\n" + "=" * 80)
print("CAUSAL STRENGTH ANALYSIS")
print("=" * 80)

for threshold in [0.01, 0.05, 0.10]:
    sig = df[df['p_value'] < threshold]
    if len(sig) > 0:
        print(f"\nFor p < {threshold}:")
        print(f"  Count: {len(sig):,}")
        print(f"  Mean |strength|: {sig['causal_strength'].abs().mean():.4f}")
        print(f"  Median |strength|: {sig['causal_strength'].abs().median():.4f}")
        print(f"  25th percentile: {sig['causal_strength'].abs().quantile(0.25):.4f}")
        print(f"  75th percentile: {sig['causal_strength'].abs().quantile(0.75):.4f}")
        print(f"  Max |strength|: {sig['causal_strength'].abs().max():.4f}")

# Causal strength histogram
plt.figure(figsize=(12, 5))

for idx, threshold in enumerate([0.05, 0.01]):
    sig = df[df['p_value'] < threshold]
    plt.subplot(1, 2, idx+1)
    if len(sig) > 0:
        plt.hist(sig['causal_strength'], bins=50, edgecolor='black', alpha=0.7)
        plt.axvline(0, color='red', linestyle='--', linewidth=2)
        plt.xlabel('Causal Strength')
        plt.ylabel('Count')
        plt.title(f'Causal Strength Distribution (p < {threshold})')
        plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('causal_strength_distribution.png', dpi=150)
print("✓ Saved plot: causal_strength_distribution.png")

# ============================================================================
# BY FACTOR
# ============================================================================

print("\n" + "=" * 80)
print("RESULTS BY FACTOR")
print("=" * 80)

print(f"\n{'Factor':<25} {'p<0.01':>8} {'p<0.05':>8} {'p<0.10':>8} {'Avg |Strength|':>15}")
print("-" * 75)

for factor in sorted(df['factor'].unique()):
    factor_df = df[df['factor'] == factor]
    count_01 = (factor_df['p_value'] < 0.01).sum()
    count_05 = (factor_df['p_value'] < 0.05).sum()
    count_10 = (factor_df['p_value'] < 0.10).sum()
    
    # Average strength for p<0.05
    sig_05 = factor_df[factor_df['p_value'] < 0.05]
    avg_strength = sig_05['causal_strength'].abs().mean() if len(sig_05) > 0 else 0
    
    print(f"{factor:<25} {count_01:8d} {count_05:8d} {count_10:8d} {avg_strength:15.4f}")

# Top factors
print("\nTop 10 factors by significant relationships (p<0.05):")
factor_counts = df[df['p_value'] < 0.05]['factor'].value_counts()
for i, (factor, count) in enumerate(factor_counts.head(10).items(), 1):
    pct = count / df['gvkey'].nunique() * 100
    print(f"  {i:2d}. {factor:<25}: {count:4d} stocks ({pct:5.1f}%)")

# ============================================================================
# BY LAG
# ============================================================================

print("\n" + "=" * 80)
print("RESULTS BY LAG")
print("=" * 80)

print(f"\n{'Lag':>5} {'p<0.01':>8} {'p<0.05':>8} {'p<0.10':>8} {'Avg |Strength|':>15}")
print("-" * 50)

for lag in sorted(df['lag'].unique()):
    lag_df = df[df['lag'] == lag]
    count_01 = (lag_df['p_value'] < 0.01).sum()
    count_05 = (lag_df['p_value'] < 0.05).sum()
    count_10 = (lag_df['p_value'] < 0.10).sum()
    
    sig_05 = lag_df[lag_df['p_value'] < 0.05]
    avg_strength = sig_05['causal_strength'].abs().mean() if len(sig_05) > 0 else 0
    
    print(f"{lag:5d} {count_01:8d} {count_05:8d} {count_10:8d} {avg_strength:15.4f}")

# ============================================================================
# STRONGEST RELATIONSHIPS
# ============================================================================

print("\n" + "=" * 80)
print("STRONGEST CAUSAL RELATIONSHIPS")
print("=" * 80)

print("\nTop 20 by causal strength (p < 0.05):")
sig = df[df['p_value'] < 0.05].copy()
sig['abs_strength'] = sig['causal_strength'].abs()
top = sig.nlargest(20, 'abs_strength')

print(f"\n{'Rank':<5} {'Ticker':<8} {'Factor':<20} {'Lag':<4} {'Strength':<10} {'P-value':<10}")
print("-" * 70)
for i, (_, row) in enumerate(top.iterrows(), 1):
    print(f"{i:<5} {row['ticker']:<8} {row['factor']:<20} {row['lag']:<4} "
          f"{row['causal_strength']:>9.4f} {row['p_value']:>9.6f}")

# ============================================================================
# RECOMMENDATION
# ============================================================================

print("\n" + "=" * 80)
print("RECOMMENDATION FOR THRESHOLD SELECTION")
print("=" * 80)

count_01 = (df['p_value'] < 0.01).sum()
count_05 = (df['p_value'] < 0.05).sum()
count_10 = (df['p_value'] < 0.10).sum()

stocks_01 = df[df['p_value'] < 0.01]['gvkey'].nunique()
stocks_05 = df[df['p_value'] < 0.05]['gvkey'].nunique()
stocks_10 = df[df['p_value'] < 0.10]['gvkey'].nunique()

print(f"\nRelationships found:")
print(f"  p < 0.01: {count_01:,} relationships across {stocks_01:,} stocks")
print(f"  p < 0.05: {count_05:,} relationships across {stocks_05:,} stocks")
print(f"  p < 0.10: {count_10:,} relationships across {stocks_10:,} stocks")

print("\nTrade-offs:")
if count_01 < 100:
    print("  ⚠ p < 0.01: Very strict, may have too few signals for portfolio")
    print("  ✓ p < 0.05: Standard academic threshold, recommended")
    print("  → p < 0.10: More signals but higher false positive rate")
elif count_01 < 500:
    print("  ✓ p < 0.01: Good balance of rigor and signal count")
    print("  → p < 0.05: More signals available if needed")
    print("  → p < 0.10: May have too many false positives")
else:
    print("  ✓ p < 0.01: Strong evidence, use this threshold")
    print("  → p < 0.05: Can be used for sensitivity analysis")

print("\nNext steps:")
print("  1. Review plots: pvalue_distribution.png, causal_strength_distribution.png")
print("  2. Decide on threshold based on:")
print("     - Number of stocks with causal factors (need 50+ for portfolio)")
print("     - Causal strength distribution (prefer |strength| > 0.15)")
print("     - Factor diversity (want multiple factors working)")
print("  3. Build portfolios using selected threshold")

print("\n" + "=" * 80)