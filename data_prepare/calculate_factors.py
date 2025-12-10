import pandas as pd
import numpy as np

print("=" * 80)
print("STEP 1, 2: CALCULATE FACTORS AND RETURNS")
print("=" * 80)

# Load cleaned WRDS data
print("\nLoading wrds_clean.csv...")
df = pd.read_csv('../data/raw/wrds_clean.csv', parse_dates=['datadate'])
print(f"Loaded: {len(df):,} rows, {df['gvkey'].nunique():,} companies")

# Sort by company and date
df = df.sort_values(['gvkey', 'datadate'])

# ============================================================================
# CALCULATE QUARTERLY RETURNS
# ============================================================================

print("\n" + "-" * 80)
print("CALCULATING QUARTERLY RETURNS")
print("-" * 80)

# Calculate quarterly return for each stock
df['quarterly_return'] = df.groupby('gvkey')['prccq'].pct_change()

print(f"✓ Calculated quarterly returns")
print(f"  Non-null returns: {df['quarterly_return'].notna().sum():,}")
print(f"  Mean return: {df['quarterly_return'].mean():.4f}")
print(f"  Median return: {df['quarterly_return'].median():.4f}")

# ============================================================================
# CALCULATE FACTORS
# ============================================================================

print("\n" + "-" * 80)
print("CALCULATING FACTORS")
print("-" * 80)

factor_count = 0

# ----------------------------------------------------------------------------
# VALUE FACTORS (4)
# ----------------------------------------------------------------------------

print("\nValue factors:")

# Market cap (needed for several ratios)
if 'mkvaltq' in df.columns and df['mkvaltq'].notna().sum() > 0:
    df['market_cap'] = df['mkvaltq']
elif 'prccq' in df.columns and 'cshoq' in df.columns:
    df['market_cap'] = df['prccq'] * df['cshoq']
else:
    print("  ✗ Cannot calculate market_cap - missing data")
    df['market_cap'] = np.nan

if df['market_cap'].notna().sum() > 0:
    print(f"  ✓ market_cap: {df['market_cap'].notna().sum():,} observations")

# P/B (Price-to-Book)
if 'market_cap' in df.columns and 'ceqq' in df.columns:
    df['pb_ratio'] = df['market_cap'] / df['ceqq'].replace(0, np.nan)
    factor_count += 1
    print(f"  ✓ pb_ratio: {df['pb_ratio'].notna().sum():,} observations")

# B/M (Book-to-Market, inverse of P/B)
if 'pb_ratio' in df.columns:
    df['bm_ratio'] = 1 / df['pb_ratio']
    factor_count += 1
    print(f"  ✓ bm_ratio: {df['bm_ratio'].notna().sum():,} observations")

# P/E (Price-to-Earnings) - using quarterly earnings
if 'prccq' in df.columns and 'ibq' in df.columns:
    # Annualize quarterly earnings (multiply by 4)
    df['eps_annual'] = df.groupby('gvkey')['ibq'].rolling(4, min_periods=4).sum().reset_index(0, drop=True)
    df['pe_ratio'] = df['prccq'] / (df['eps_annual'] / df['cshoq']).replace(0, np.nan)
    factor_count += 1
    print(f"  ✓ pe_ratio: {df['pe_ratio'].notna().sum():,} observations")

# P/S (Price-to-Sales)
if 'market_cap' in df.columns and 'saleq' in df.columns:
    df['sales_annual'] = df.groupby('gvkey')['saleq'].rolling(4, min_periods=4).sum().reset_index(0, drop=True)
    df['ps_ratio'] = df['market_cap'] / df['sales_annual'].replace(0, np.nan)
    factor_count += 1
    print(f"  ✓ ps_ratio: {df['ps_ratio'].notna().sum():,} observations")

# ----------------------------------------------------------------------------
# PROFITABILITY FACTORS (5)
# ----------------------------------------------------------------------------

print("\nProfitability factors:")

# ROE (Return on Equity)
if 'ibq' in df.columns and 'ceqq' in df.columns:
    # Annualize quarterly income
    df['income_annual'] = df.groupby('gvkey')['ibq'].rolling(4, min_periods=4).sum().reset_index(0, drop=True)
    df['roe'] = df['income_annual'] / df['ceqq'].replace(0, np.nan)
    factor_count += 1
    print(f"  ✓ roe: {df['roe'].notna().sum():,} observations")

# ROA (Return on Assets)
if 'income_annual' in df.columns and 'atq' in df.columns:
    df['roa'] = df['income_annual'] / df['atq'].replace(0, np.nan)
    factor_count += 1
    print(f"  ✓ roa: {df['roa'].notna().sum():,} observations")

# Gross Margin
if 'saleq' in df.columns and 'cogsq' in df.columns:
    df['gross_margin'] = (df['saleq'] - df['cogsq']) / df['saleq'].replace(0, np.nan)
    factor_count += 1
    print(f"  ✓ gross_margin: {df['gross_margin'].notna().sum():,} observations")

# Operating Margin
if 'oiadpq' in df.columns and 'saleq' in df.columns:
    df['operating_margin'] = df['oiadpq'] / df['saleq'].replace(0, np.nan)
    factor_count += 1
    print(f"  ✓ operating_margin: {df['operating_margin'].notna().sum():,} observations")

# Net Margin
if 'ibq' in df.columns and 'saleq' in df.columns:
    df['net_margin'] = df['ibq'] / df['saleq'].replace(0, np.nan)
    factor_count += 1
    print(f"  ✓ net_margin: {df['net_margin'].notna().sum():,} observations")

# ----------------------------------------------------------------------------
# INVESTMENT FACTORS (3)
# ----------------------------------------------------------------------------

print("\nInvestment factors:")

# Asset Growth (YoY = 4 quarters ago)
if 'atq' in df.columns:
    df['asset_growth'] = df.groupby('gvkey')['atq'].pct_change(4)
    factor_count += 1
    print(f"  ✓ asset_growth: {df['asset_growth'].notna().sum():,} observations")

# Inventory Growth (YoY)
if 'invtq' in df.columns:
    df['inventory_growth'] = df.groupby('gvkey')['invtq'].pct_change(4)
    factor_count += 1
    print(f"  ✓ inventory_growth: {df['inventory_growth'].notna().sum():,} observations")

# CapEx / Assets
if 'capxy' in df.columns and 'atq' in df.columns:
    df['capex_to_assets'] = df['capxy'] / df['atq'].replace(0, np.nan)
    factor_count += 1
    print(f"  ✓ capex_to_assets: {df['capex_to_assets'].notna().sum():,} observations")

# ----------------------------------------------------------------------------
# LEVERAGE FACTORS (2)
# ----------------------------------------------------------------------------

print("\nLeverage factors:")

# Debt-to-Equity
if 'ltq' in df.columns and 'ceqq' in df.columns:
    df['debt_to_equity'] = df['ltq'] / df['ceqq'].replace(0, np.nan)
    factor_count += 1
    print(f"  ✓ debt_to_equity: {df['debt_to_equity'].notna().sum():,} observations")

# Long-term Debt Ratio
if 'dlttq' in df.columns and 'atq' in df.columns:
    df['lt_debt_ratio'] = df['dlttq'] / df['atq'].replace(0, np.nan)
    factor_count += 1
    print(f"  ✓ lt_debt_ratio: {df['lt_debt_ratio'].notna().sum():,} observations")

# ----------------------------------------------------------------------------
# QUALITY FACTORS (3)
# ----------------------------------------------------------------------------

print("\nQuality factors:")

# Current Ratio (Liquidity)
if 'actq' in df.columns and 'lctq' in df.columns:
    df['current_ratio'] = df['actq'] / df['lctq'].replace(0, np.nan)
    factor_count += 1
    print(f"  ✓ current_ratio: {df['current_ratio'].notna().sum():,} observations")

# Cash / Assets
if 'cheq' in df.columns and 'atq' in df.columns:
    df['cash_to_assets'] = df['cheq'] / df['atq'].replace(0, np.nan)
    factor_count += 1
    print(f"  ✓ cash_to_assets: {df['cash_to_assets'].notna().sum():,} observations")

# Earnings Quality (Operating CF / Net Income)
if 'oancfy' in df.columns and 'income_annual' in df.columns:
    df['earnings_quality'] = df['oancfy'] / df['income_annual'].replace(0, np.nan)
    factor_count += 1
    print(f"  ✓ earnings_quality: {df['earnings_quality'].notna().sum():,} observations")

# ----------------------------------------------------------------------------
# SIZE FACTOR (1)
# ----------------------------------------------------------------------------

print("\nSize factor:")

# Log Market Cap
if 'market_cap' in df.columns:
    df['log_market_cap'] = np.log(df['market_cap'].replace(0, np.nan))
    factor_count += 1
    print(f"  ✓ log_market_cap: {df['log_market_cap'].notna().sum():,} observations")

# ----------------------------------------------------------------------------
# MOMENTUM FACTORS (2)
# ----------------------------------------------------------------------------

print("\nMomentum factors:")

# 12-month momentum (skip last month = 3 quarters)
df['momentum_12m'] = df.groupby('gvkey')['prccq'].pct_change(4)
factor_count += 1
print(f"  ✓ momentum_12m: {df['momentum_12m'].notna().sum():,} observations")

# 6-month momentum (2 quarters)
df['momentum_6m'] = df.groupby('gvkey')['prccq'].pct_change(2)
factor_count += 1
print(f"  ✓ momentum_6m: {df['momentum_6m'].notna().sum():,} observations")

# ============================================================================
# SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)

print(f"\nTotal factors calculated: {factor_count}")
print(f"Dataset shape: {df.shape}")
print(f"Date range: {df['datadate'].min()} to {df['datadate'].max()}")

# List all factor columns
factor_columns = [
    'pb_ratio', 'bm_ratio', 'pe_ratio', 'ps_ratio',
    'roe', 'roa', 'gross_margin', 'operating_margin', 'net_margin',
    'asset_growth', 'inventory_growth', 'capex_to_assets',
    'debt_to_equity', 'lt_debt_ratio',
    'current_ratio', 'cash_to_assets', 'earnings_quality',
    'log_market_cap',
    'momentum_12m', 'momentum_6m'
]

print("\nFactor completeness:")
for factor in factor_columns:
    if factor in df.columns:
        count = df[factor].notna().sum()
        pct = count / len(df) * 100
        print(f"  {factor:20s}: {count:8,} ({pct:5.1f}%)")

# Save
output_file = '../data/processed/factors_calculated.csv'
print(f"\nSaving to {output_file}...")
df.to_csv(output_file, index=False)
print(f"✓ Saved {len(df):,} rows")

print("\n" + "=" * 80)
print("STEP 1, 2 COMPLETE")
print("=" * 80)
print(f"\nNext: Run filter_top1000.py to select top stocks")