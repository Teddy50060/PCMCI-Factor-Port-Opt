import pandas as pd
import numpy as np

print("=" * 80)
print("COMPREHENSIVE NaN ANALYSIS")
print("=" * 80)

# Load data
print("\nLoading factors_calculated_with_sector.csv...")
df = pd.read_csv('factors_calculated_with_sector.csv', parse_dates=['datadate'])
print(f"Loaded: {len(df):,} rows, {df['gvkey'].nunique():,} companies")

# ============================================================================
# CATEGORIZE FACTORS
# ============================================================================

FACTOR_CATEGORIES = {
    'Scale (Can Extrapolate)': {
        'market_cap': 'Market Cap',
        'log_market_cap': 'Log Market Cap',
        'atq': 'Total Assets',
        'ceqq': 'Book Equity',
        'saleq': 'Quarterly Sales',
        'ltq': 'Total Liabilities',
        'invtq': 'Inventory',
        'cheq': 'Cash'
    },
    
    'Valuation Ratios (CANNOT Extrapolate)': {
        'pb_ratio': 'Price-to-Book',
        'bm_ratio': 'Book-to-Market',
        'pe_ratio': 'Price-to-Earnings',
        'ps_ratio': 'Price-to-Sales'
    },
    
    'Profitability Ratios (CANNOT Extrapolate)': {
        'roe': 'Return on Equity',
        'roa': 'Return on Assets',
        'gross_margin': 'Gross Margin',
        'operating_margin': 'Operating Margin',
        'net_margin': 'Net Margin'
    },
    
    'Growth Rates (Derived, CANNOT Extrapolate)': {
        'asset_growth': 'Asset Growth YoY',
        'inventory_growth': 'Inventory Growth YoY',
        'momentum_12m': '12-month Momentum',
        'momentum_6m': '6-month Momentum',
        'quarterly_return': 'Quarterly Return'
    },
    
    'Leverage Ratios (CANNOT Extrapolate)': {
        'debt_to_equity': 'Debt-to-Equity',
        'lt_debt_ratio': 'LT Debt Ratio'
    },
    
    'Quality Ratios (CANNOT Extrapolate)': {
        'current_ratio': 'Current Ratio',
        'cash_to_assets': 'Cash-to-Assets',
        'earnings_quality': 'Earnings Quality'
    },
    
    'Other': {
        'capex_to_assets': 'CapEx-to-Assets'
    }
}

# Flatten for analysis
all_factors = {}
factor_to_category = {}
for category, factors in FACTOR_CATEGORIES.items():
    all_factors.update(factors)
    for factor in factors.keys():
        factor_to_category[factor] = category

# ============================================================================
# OVERALL NaN STATISTICS BY FACTOR
# ============================================================================

print("\n" + "=" * 80)
print("NaN STATISTICS BY FACTOR CATEGORY")
print("=" * 80)

for category, factors in FACTOR_CATEGORIES.items():
    print(f"\n{category}:")
    print(f"{'Factor':<25} {'Missing %':>10} {'Companies w/ Data':>18}")
    print("-" * 60)
    
    for factor, name in factors.items():
        if factor in df.columns:
            missing_pct = df[factor].isna().sum() / len(df) * 100
            companies_with_data = df[df[factor].notna()]['gvkey'].nunique()
            total_companies = df['gvkey'].nunique()
            print(f"{name:<25} {missing_pct:>9.1f}% {companies_with_data:>10,} / {total_companies:,}")

# ============================================================================
# NaN BY SECTOR
# ============================================================================

print("\n" + "=" * 80)
print("NaN BY SECTOR (Key Factors)")
print("=" * 80)

key_factors = ['market_cap', 'pb_ratio', 'roe', 'momentum_12m']
sectors = df['sector'].unique()

print(f"\n{'Sector':<30}", end='')
for factor in key_factors:
    print(f"{factor:>15}", end='')
print()
print("-" * 90)

for sector in sorted(sectors):
    sector_data = df[df['sector'] == sector]
    print(f"{sector:<30}", end='')
    
    for factor in key_factors:
        if factor in df.columns:
            missing_pct = sector_data[factor].isna().sum() / len(sector_data) * 100
            print(f"{missing_pct:>14.1f}%", end='')
    print()

# ============================================================================
# LEADING NaN ANALYSIS (IPO Effect)
# ============================================================================

print("\n" + "=" * 80)
print("LEADING NaN ANALYSIS (Companies Born After 2015)")
print("=" * 80)

leading_nan_analysis = []

for gvkey in df['gvkey'].unique():
    stock = df[df['gvkey'] == gvkey].sort_values('datadate')
    ticker = stock['tic'].iloc[0]
    sector = stock['sector'].iloc[0]
    first_date = stock['datadate'].min()
    n_quarters = len(stock)
    
    # Check market_cap (proxy for company existence)
    if 'market_cap' in stock.columns:
        mc_values = stock['market_cap'].values
        first_valid_idx = np.where(~pd.isna(mc_values))[0]
        
        if len(first_valid_idx) > 0:
            leading_nans = first_valid_idx[0]
            
            # Only count if significant (>4 quarters = 1 year)
            if leading_nans > 4:
                leading_nan_analysis.append({
                    'gvkey': gvkey,
                    'ticker': ticker,
                    'sector': sector,
                    'first_date': first_date,
                    'n_quarters': n_quarters,
                    'leading_nans': leading_nans,
                    'leading_years': leading_nans / 4
                })

df_leading = pd.DataFrame(leading_nan_analysis)

if len(df_leading) > 0:
    print(f"\nCompanies with significant leading NaNs (>1 year):")
    print(f"  Total: {len(df_leading):,} companies")
    print(f"  Average leading NaNs: {df_leading['leading_nans'].mean():.1f} quarters ({df_leading['leading_years'].mean():.1f} years)")
    
    print(f"\nBy sector:")
    for sector in df_leading['sector'].unique():
        sector_count = len(df_leading[df_leading['sector'] == sector])
        avg_leading = df_leading[df_leading['sector'] == sector]['leading_years'].mean()
        print(f"  {sector:<30}: {sector_count:3d} companies, avg {avg_leading:.1f} years")
    
    print(f"\nDistribution of leading NaN duration:")
    print(f"  1-2 years: {len(df_leading[df_leading['leading_years'] <= 2]):,} companies")
    print(f"  2-3 years: {len(df_leading[(df_leading['leading_years'] > 2) & (df_leading['leading_years'] <= 3)]):,} companies")
    print(f"  3-5 years: {len(df_leading[(df_leading['leading_years'] > 3) & (df_leading['leading_years'] <= 5)]):,} companies")
    print(f"  >5 years:  {len(df_leading[df_leading['leading_years'] > 5]):,} companies")
    
    print(f"\n  Sample companies with long leading NaNs:")
    sample = df_leading.nlargest(10, 'leading_years')[['ticker', 'sector', 'leading_years', 'first_date']]
    for _, row in sample.iterrows():
        print(f"    {row['ticker']:6s} ({row['sector'][:20]:20s}): {row['leading_years']:.1f} years, started {row['first_date'].year}")

# ============================================================================
# MIDDLE GAP ANALYSIS
# ============================================================================

print("\n" + "=" * 80)
print("MIDDLE GAP ANALYSIS (Missing Quarters)")
print("=" * 80)

gap_analysis = []

for gvkey in df['gvkey'].unique()[:200]:  # Sample 200 stocks
    stock = df[df['gvkey'] == gvkey].sort_values('datadate')
    
    for factor in ['pb_ratio', 'roe', 'market_cap']:
        if factor not in stock.columns:
            continue
            
        values = stock[factor].values
        is_nan = pd.isna(values)
        
        if is_nan.any():
            # Find first and last valid
            valid_idx = np.where(~is_nan)[0]
            if len(valid_idx) >= 2:
                first_valid = valid_idx[0]
                last_valid = valid_idx[-1]
                
                # Count NaNs in middle
                middle_nans = is_nan[first_valid:last_valid+1].sum()
                
                if middle_nans > 0:
                    # Find longest consecutive gap
                    gaps = []
                    current_gap = 0
                    for i in range(first_valid, last_valid+1):
                        if is_nan[i]:
                            current_gap += 1
                        else:
                            if current_gap > 0:
                                gaps.append(current_gap)
                            current_gap = 0
                    if current_gap > 0:
                        gaps.append(current_gap)
                    
                    max_gap = max(gaps) if gaps else 0
                    
                    gap_analysis.append({
                        'factor': factor,
                        'middle_nans': middle_nans,
                        'max_gap': max_gap,
                        'n_gaps': len(gaps)
                    })

df_gaps = pd.DataFrame(gap_analysis)

if len(df_gaps) > 0:
    print(f"\nMiddle gap statistics (sample of 200 stocks):")
    print(f"\nBy factor:")
    for factor in df_gaps['factor'].unique():
        factor_gaps = df_gaps[df_gaps['factor'] == factor]
        print(f"\n  {factor}:")
        print(f"    Average middle NaNs: {factor_gaps['middle_nans'].mean():.1f} quarters")
        print(f"    Average max gap: {factor_gaps['max_gap'].mean():.1f} quarters")
        print(f"    Gaps ≤3 quarters: {len(factor_gaps[factor_gaps['max_gap'] <= 3]):,} / {len(factor_gaps):,}")
        print(f"    Gaps >3 quarters: {len(factor_gaps[factor_gaps['max_gap'] > 3]):,} / {len(factor_gaps):,}")

# ============================================================================
# RECOMMENDATIONS
# ============================================================================

print("\n" + "=" * 80)
print("DATA-DRIVEN RECOMMENDATIONS")
print("=" * 80)

print("\n1. SCALE VARIABLES (market_cap, sales, assets):")
if len(df_leading) > 0:
    short_leading = len(df_leading[df_leading['leading_years'] <= 2])
    print(f"   - {short_leading:,} companies have ≤2 years leading NaNs")
    print(f"   → CAN try backward extrapolation for these")
    
    long_leading = len(df_leading[df_leading['leading_years'] > 2])
    print(f"   - {long_leading:,} companies have >2 years leading NaNs")
    print(f"   → DROP these (too much guessing)")

print("\n2. RATIO VARIABLES (P/B, ROE, margins):")
print(f"   - Never extrapolate (not predictable from cohort)")
if len(df_gaps) > 0:
    short_gaps = len(df_gaps[df_gaps['max_gap'] <= 3]) / len(df_gaps) * 100
    print(f"   - {short_gaps:.0f}% of gaps are ≤3 quarters")
    print(f"   → Interpolate short gaps, drop long gaps")

print("\n3. SECTOR BIAS:")
# Check which sectors have most missing data
print("   (Check table above for sector-specific patterns)")

print("\n" + "=" * 80)
print("NEXT STEP")
print("=" * 80)
print("""
Based on this analysis, do you want to:
  A) Implement backward extrapolation for scale variables (<2 year gaps)
  B) Just interpolate short gaps (≤3 quarters) and drop the rest
  C) Combination: Extrapolate scale, interpolate ratios, drop long gaps
""")