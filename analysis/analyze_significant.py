import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sys
from pathlib import Path

# ============================================================================
# CONFIGURATION
# ============================================================================

# File paths
DATA_DIR = Path('data/results')
INPUT_FILE = DATA_DIR / 'pcmci_results.csv'
OUTPUT_FILE = DATA_DIR / 'pcmci_significant.csv'
REPORT_FILE = DATA_DIR / 'pcmci_analysis_report.txt'

# Analysis parameters
SIGNIFICANCE_LEVEL = 0.05  # Main threshold for analysis
THRESHOLDS_TO_TEST = [0.01, 0.05, 0.10]  # For comparison

# ============================================================================
# LOGGER CLASS
# ============================================================================

class Logger:
    """Redirect output to both console and file."""
    def __init__(self, filename):
        self.terminal = sys.stdout
        self.log = open(filename, 'w')
    
    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)
    
    def flush(self):
        self.terminal.flush()
        self.log.flush()
    
    def close(self):
        self.log.close()

# ============================================================================
# MAIN ANALYSIS
# ============================================================================

def main():
    # Redirect output
    logger = Logger(REPORT_FILE)
    sys.stdout = logger
    
    print("=" * 80)
    print("PCMCI CAUSALITY ANALYSIS")
    print("=" * 80)
    
    # Load data
    print(f"\nLoading results from: {INPUT_FILE}")
    df = pd.read_csv(INPUT_FILE)
    
    print(f"Total tests: {len(df):,}")
    print(f"Stocks tested: {df['gvkey'].nunique()}")
    print(f"Factors tested: {df['factor'].nunique()}")
    
    # ========================================================================
    # SIGNIFICANCE ANALYSIS
    # ========================================================================
    
    print("\n" + "=" * 80)
    print("SIGNIFICANCE THRESHOLDS")
    print("=" * 80)
    
    for threshold in THRESHOLDS_TO_TEST:
        significant_results = df[df['p_value'] < threshold]
        num_stocks = significant_results['gvkey'].nunique()
        pct_tests = len(significant_results) / len(df) * 100
        pct_stocks = num_stocks / df['gvkey'].nunique() * 100
        
        print(f"\np < {threshold}:")
        print(f"  Causal links: {len(significant_results):,} ({pct_tests:.1f}% of tests)")
        print(f"  Stocks affected: {num_stocks} ({pct_stocks:.1f}%)")
        if num_stocks > 0:
            print(f"  Avg links per stock: {len(significant_results)/num_stocks:.1f}")
    
    # ========================================================================
    # MAIN ANALYSIS AT SELECTED SIGNIFICANCE LEVEL
    # ========================================================================
    
    print(f"\n{'=' * 80}")
    print(f"DETAILED ANALYSIS AT p < {SIGNIFICANCE_LEVEL}")
    print("=" * 80)
    
    significant_df = df[df['p_value'] < SIGNIFICANCE_LEVEL].copy()
    
    if len(significant_df) == 0:
        print(f"\n⚠ No significant results at p < {SIGNIFICANCE_LEVEL}")
        logger.close()
        sys.stdout = logger.terminal
        return
    
    # ========================================================================
    # FACTOR RANKING
    # ========================================================================
    
    print("\n" + "-" * 80)
    print("CAUSAL FACTORS RANKED BY PREVALENCE")
    print("-" * 80)
    
    print(f"\n{'Factor':<25} {'# Stocks':>10} {'% Stocks':>10} {'Avg |Strength|':>15}")
    print("-" * 70)
    
    factor_stats = (
        significant_df.groupby('factor')
        .agg({
            'gvkey': 'nunique',
            'causal_strength': lambda x: x.abs().mean()
        })
        .rename(columns={'gvkey': 'num_stocks', 'causal_strength': 'avg_strength'})
        .sort_values('num_stocks', ascending=False)
    )
    
    total_stocks = df['gvkey'].nunique()
    for factor, row in factor_stats.iterrows():
        pct = row['num_stocks'] / total_stocks * 100
        print(f"{factor:<25} {int(row['num_stocks']):>10d} {pct:>9.1f}% {row['avg_strength']:>15.4f}")
    
    # ========================================================================
    # LAG DISTRIBUTION
    # ========================================================================
    
    print("\n" + "-" * 80)
    print("CAUSAL LAG DISTRIBUTION")
    print("-" * 80)
    
    print(f"\n{'Lag':<8} {'Count':>10} {'% of Total':>12} {'Avg |Strength|':>15}")
    print("-" * 55)
    
    lag_stats = (
        significant_df.groupby('lag')
        .agg({
            'gvkey': 'count',
            'causal_strength': lambda x: x.abs().mean()
        })
        .rename(columns={'gvkey': 'count', 'causal_strength': 'avg_strength'})
    )
    
    for lag, row in lag_stats.iterrows():
        pct = row['count'] / len(significant_df) * 100
        print(f"{int(lag):<8d} {int(row['count']):>10d} {pct:>11.1f}% {row['avg_strength']:>15.4f}")
    
    # ========================================================================
    # STRONGEST RELATIONSHIPS
    # ========================================================================
    
    print("\n" + "-" * 80)
    print(f"TOP 20 STRONGEST CAUSAL RELATIONSHIPS")
    print("-" * 80)
    
    strongest_threshold = 0.01  # Use stricter threshold for "strongest"
    strong_df = df[df['p_value'] < strongest_threshold].copy()
    
    if len(strong_df) > 0:
        strong_df['abs_strength'] = strong_df['causal_strength'].abs()
        top_relationships = strong_df.nlargest(20, 'abs_strength')
        
        print(f"\n{'Ticker':<8} {'Factor':<20} {'Lag':<5} {'Strength':>10} {'P-value':>10}")
        print("-" * 60)
        
        for _, row in top_relationships.iterrows():
            print(f"{row['ticker']:<8} {row['factor']:<20} {row['lag']:<5d} "
                  f"{row['causal_strength']:>10.4f} {row['p_value']:>10.6f}")
    else:
        print(f"\nNo results at p < {strongest_threshold}")
    
    # ========================================================================
    # STRENGTH DISTRIBUTION
    # ========================================================================
    
    print("\n" + "-" * 80)
    print("CAUSAL STRENGTH DISTRIBUTION")
    print("-" * 80)
    
    for threshold in THRESHOLDS_TO_TEST:
        threshold_df = df[df['p_value'] < threshold]
        if len(threshold_df) > 0:
            strengths = threshold_df['causal_strength'].abs()
            print(f"\np < {threshold}:")
            print(f"  Mean |strength|: {strengths.mean():.4f}")
            print(f"  Median |strength|: {strengths.median():.4f}")
            print(f"  25th percentile: {strengths.quantile(0.25):.4f}")
            print(f"  75th percentile: {strengths.quantile(0.75):.4f}")
    
    # ========================================================================
    # STOCKS BY NUMBER OF FACTORS
    # ========================================================================
    
    print("\n" + "-" * 80)
    print("DISTRIBUTION: CAUSAL FACTORS PER STOCK")
    print("-" * 80)
    
    factors_per_stock = significant_df.groupby('gvkey').size()
    
    print(f"\n{'# Factors':<12} {'# Stocks':>10} {'% of Total':>12}")
    print("-" * 40)
    
    factor_distribution = factors_per_stock.value_counts().sort_index()
    total_stocks_with_factors = len(factors_per_stock)  # Total stocks that have at least 1 factor
    for num_factors, num_stocks in factor_distribution.items():
        pct = num_stocks / total_stocks_with_factors * 100
        print(f"{int(num_factors):<12d} {int(num_stocks):>10d} {pct:>11.1f}%")
    
    print(f"\nMean factors per stock: {factors_per_stock.mean():.1f}")
    print(f"Median factors per stock: {factors_per_stock.median():.1f}")
    
    # ========================================================================
    # TOP STOCKS
    # ========================================================================
    
    print("\n" + "-" * 80)
    print("STOCKS WITH MOST CAUSAL FACTORS")
    print("-" * 80)
    
    top_stocks = factors_per_stock.nlargest(10)
    
    print(f"\n{'Ticker':<10} {'# Factors':>12} {'Top Factors'}")
    print("-" * 80)
    
    for gvkey, num_factors in top_stocks.items():
        ticker = df[df['gvkey'] == gvkey]['ticker'].iloc[0]
        stock_factors = significant_df[significant_df['gvkey'] == gvkey]['factor'].unique()
        factors_str = ', '.join(stock_factors[:5])
        if len(stock_factors) > 5:
            factors_str += f" ... (+{len(stock_factors)-5})"
        print(f"{ticker:<10} {int(num_factors):>12d} {factors_str}")
    
    # ========================================================================
    # SAVE RESULTS
    # ========================================================================
    
    print("\n" + "=" * 80)
    print("SAVING RESULTS")
    print("=" * 80)
    
    significant_df.to_csv(OUTPUT_FILE, index=False)
    print(f"\n✓ Saved {len(significant_df):,} significant relationships")
    print(f"  Output: {OUTPUT_FILE}")
    
    # ========================================================================
    # SUMMARY
    # ========================================================================
    
    print("\n" + "=" * 80)
    print("EXECUTIVE SUMMARY")
    print("=" * 80)
    
    num_stocks_with_causality = significant_df['gvkey'].nunique()
    pct_stocks = num_stocks_with_causality / df['gvkey'].nunique() * 100
    avg_strength = significant_df['causal_strength'].abs().mean()
    
    print(f"""
Significance level: p < {SIGNIFICANCE_LEVEL}

Key findings:
- {len(significant_df):,} causal relationships detected
- {num_stocks_with_causality} / {df['gvkey'].nunique()} stocks affected ({pct_stocks:.0f}%)
- Average causal strength: {avg_strength:.3f}

Top 5 factors:
{factor_stats.head(5)['num_stocks'].to_string()}

Interpretation:
- Quarterly fundamentals show predictive power
- Moderate causal strength ({avg_strength:.2f}) is typical
- Lag-{lag_stats['count'].idxmax()} shows highest frequency
- Multiple factors often work together
""")
    
    print("=" * 80)
    
    # Close logger
    logger.close()
    sys.stdout = logger.terminal
    print(f"\n✓ Analysis complete")
    print(f"  Report saved: {REPORT_FILE}")
    print(f"  Data saved: {OUTPUT_FILE}")

if __name__ == '__main__':
    main()