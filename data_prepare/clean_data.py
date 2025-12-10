import pandas as pd
import numpy as np
from scipy import interpolate

print("=" * 80)
print("SMART DATA CLEANING - THREE-TIER STRATEGY")
print("=" * 80)
print("Strategy: Sector cohort extrapolation + interpolation")
print("=" * 80)

# Load data
df = pd.read_csv('../data/processed/factors_calculated_with_sector.csv', parse_dates=['datadate'])
print(f"\nLoaded: {len(df):,} rows, {df['gvkey'].nunique():,} companies")

# ============================================================================
# FACTOR CATEGORIZATION
# ============================================================================

SCALE_VARIABLES = ['market_cap', 'log_market_cap', 'atq', 'ceqq', 'saleq', 'ltq', 'cheq']
RATIO_VARIABLES = ['pb_ratio', 'bm_ratio', 'pe_ratio', 'ps_ratio', 'roe', 'roa', 
                   'gross_margin', 'operating_margin', 'net_margin', 'debt_to_equity', 
                   'lt_debt_ratio', 'current_ratio', 'cash_to_assets', 'earnings_quality']
DERIVED_VARIABLES = ['momentum_12m', 'momentum_6m', 'asset_growth', 'inventory_growth', 
                     'quarterly_return', 'capex_to_assets']

ALL_FACTORS = SCALE_VARIABLES + RATIO_VARIABLES + DERIVED_VARIABLES

# ============================================================================
# STEP 1: CALCULATE SECTOR COHORT GROWTH RATES
# ============================================================================

print("\n" + "-" * 80)
print("STEP 1: CALCULATE SECTOR COHORT GROWTH RATES")
print("-" * 80)

def calculate_sector_growth_rates(df, sector, variable, years=3):
    """Calculate typical growth rate for mature companies in sector"""
    
    sector_df = df[df['sector'] == sector].copy()
    
    # Find mature companies (started by 2016 and have 20+ quarters)
    mature_companies = []
    for gvkey in sector_df['gvkey'].unique():
        stock = sector_df[sector_df['gvkey'] == gvkey].sort_values('datadate')
        if len(stock) >= 20 and stock['datadate'].min().year <= 2016:
            # Check if variable has data in first year
            first_year = stock.head(4)[variable]
            if first_year.notna().sum() >= 2:
                mature_companies.append(gvkey)
    
    if len(mature_companies) < 5:
        return None  # Not enough mature companies
    
    # Calculate growth rates
    growth_rates = []
    quarters = years * 4
    
    for gvkey in mature_companies[:30]:  # Sample max 30
        stock = sector_df[sector_df['gvkey'] == gvkey].sort_values('datadate')
        values = stock[variable].dropna()
        
        if len(values) >= quarters:
            start = values.iloc[0]
            end = values.iloc[min(quarters-1, len(values)-1)]
            
            if start > 0 and end > 0:
                cagr = (end / start) ** (1/years) - 1
                # Filter outliers (growth >200% or decline >50% per year)
                if -0.5 < cagr < 2.0:
                    growth_rates.append(cagr)
    
    if len(growth_rates) >= 5:
        return np.median(growth_rates)  # Median is robust
    
    return None

# Calculate growth rates for each sector
sector_growth = {}
for sector in df['sector'].unique():
    print(f"\n{sector}:")
    sector_growth[sector] = {}
    
    for var in ['market_cap', 'saleq', 'atq', 'ceqq']:
        if var in df.columns:
            growth = calculate_sector_growth_rates(df, sector, var)
            if growth is not None:
                sector_growth[sector][var] = growth
                print(f"  {var:15s}: {growth:+.1%} annual growth")
            else:
                sector_growth[sector][var] = 0.10  # Default 10%
                print(f"  {var:15s}: Using default 10%")

# ============================================================================
# STEP 2: BACKWARD EXTRAPOLATION (SCALE VARIABLES)
# ============================================================================

print("\n" + "-" * 80)
print("STEP 2: BACKWARD EXTRAPOLATION (≤2 YEARS LEADING NaNs)")
print("-" * 80)

df_clean = df.copy()
extrapolation_stats = {'attempted': 0, 'successful': 0, 'dropped': 0}

for gvkey in df['gvkey'].unique():
    stock = df_clean[df_clean['gvkey'] == gvkey].sort_values('datadate').copy()
    sector = stock['sector'].iloc[0]
    
    # Check leading NaNs in market_cap (proxy for existence)
    if 'market_cap' not in stock.columns:
        continue
        
    mc_values = stock['market_cap'].values
    is_nan = pd.isna(mc_values)
    
    if not is_nan.any():
        continue  # No missing data
    
    first_valid_idx = np.where(~is_nan)[0]
    if len(first_valid_idx) == 0:
        # All NaN, drop company
        df_clean = df_clean[df_clean['gvkey'] != gvkey]
        extrapolation_stats['dropped'] += 1
        continue
    
    first_valid = first_valid_idx[0]
    leading_nans = first_valid
    leading_years = leading_nans / 4
    
    if leading_nans == 0:
        continue  # No leading NaNs
    
    if leading_years > 2:
        # Too many leading NaNs, drop company
        df_clean = df_clean[df_clean['gvkey'] != gvkey]
        extrapolation_stats['dropped'] += 1
        continue
    
    # Extrapolate scale variables
    extrapolation_stats['attempted'] += 1
    
    for var in SCALE_VARIABLES:
        if var not in stock.columns:
            continue
            
        values = stock[var].values
        var_first_valid_idx = np.where(~pd.isna(values))[0]
        
        if len(var_first_valid_idx) == 0:
            continue
        
        var_first_valid = var_first_valid_idx[0]
        
        if var_first_valid > 0:  # Has leading NaNs
            # Get growth rate
            growth_rate = sector_growth.get(sector, {}).get(var, 0.10)
            quarterly_growth = (1 + growth_rate) ** (1/4)  # Convert annual to quarterly
            
            # Extrapolate backwards
            first_value = values[var_first_valid]
            for i in range(var_first_valid - 1, -1, -1):
                extrapolated = values[i+1] / quarterly_growth
                stock.loc[stock.index[i], var] = extrapolated
            
            # Update main dataframe
            df_clean.loc[df_clean['gvkey'] == gvkey, var] = stock[var].values
    
    extrapolation_stats['successful'] += 1

print(f"\nExtrapolation results:")
print(f"  Attempted: {extrapolation_stats['attempted']:,} companies")
print(f"  Successful: {extrapolation_stats['successful']:,} companies")
print(f"  Dropped (>2 years): {extrapolation_stats['dropped']:,} companies")
print(f"  Remaining companies: {df_clean['gvkey'].nunique():,}")

# ============================================================================
# STEP 3: INTERPOLATION (ALL VARIABLES)
# ============================================================================

print("\n" + "-" * 80)
print("STEP 3: INTERPOLATE SHORT GAPS")
print("-" * 80)

interpolation_stats = {}

for var_category, variables in [
    ('Scale', SCALE_VARIABLES),
    ('Ratio', RATIO_VARIABLES),
    ('Derived', DERIVED_VARIABLES)
]:
    print(f"\n{var_category} variables:")
    
    max_gap = 3 if var_category != 'Derived' else 2
    
    for var in variables:
        if var not in df_clean.columns:
            continue
            
        before_nans = df_clean[var].isna().sum()
        
        # Interpolate within each stock
        df_clean[var] = df_clean.groupby('gvkey')[var].apply(
            lambda x: x.interpolate(method='linear', limit=max_gap, limit_area='inside')
        ).values
        
        after_nans = df_clean[var].isna().sum()
        filled = before_nans - after_nans
        
        if filled > 0:
            print(f"  {var:20s}: Filled {filled:6,} NaNs")

# ============================================================================
# STEP 4: DROP TRAILING NaNs & QUALITY FILTER
# ============================================================================

print("\n" + "-" * 80)
print("STEP 4: QUALITY FILTERING")
print("-" * 80)

print("\nRemoving trailing NaNs (companies that delisted)...")
initial_rows = len(df_clean)

for gvkey in df_clean['gvkey'].unique():
    stock = df_clean[df_clean['gvkey'] == gvkey].sort_values('datadate')
    
    # Find last valid market_cap observation
    if 'market_cap' in stock.columns:
        mc_values = stock['market_cap'].values
        valid_idx = np.where(~pd.isna(mc_values))[0]
        
        if len(valid_idx) > 0:
            last_valid = valid_idx[-1]
            # Drop everything after last valid
            if last_valid < len(stock) - 1:
                indices_to_drop = stock.index[last_valid+1:]
                df_clean = df_clean.drop(indices_to_drop)

print(f"  Removed {initial_rows - len(df_clean):,} trailing rows")

# Require minimum data quality
print("\nFiltering for data quality...")
print("  Requirement: 30+ quarters per company")

quarters_per_company = df_clean.groupby('gvkey').size()
valid_companies = quarters_per_company[quarters_per_company >= 30].index
df_clean = df_clean[df_clean['gvkey'].isin(valid_companies)]

print(f"  Kept {len(valid_companies):,} companies with 30+ quarters")

# ============================================================================
# SUMMARY STATISTICS
# ============================================================================

print("\n" + "=" * 80)
print("CLEANING SUMMARY")
print("=" * 80)

print(f"\nBefore cleaning:")
print(f"  Companies: {df['gvkey'].nunique():,}")
print(f"  Rows: {len(df):,}")

print(f"\nAfter cleaning:")
print(f"  Companies: {df_clean['gvkey'].nunique():,}")
print(f"  Rows: {len(df_clean):,}")
print(f"  Dropped: {df['gvkey'].nunique() - df_clean['gvkey'].nunique():,} companies")

print(f"\nMissing data reduction:")
for category, variables in [
    ('Scale Variables', SCALE_VARIABLES[:4]),
    ('Ratio Variables', RATIO_VARIABLES[:4])
]:
    print(f"\n{category}:")
    for var in variables:
        if var in df.columns and var in df_clean.columns:
            before = df[var].isna().sum() / len(df) * 100
            after = df_clean[var].isna().sum() / len(df_clean) * 100
            improvement = before - after
            print(f"  {var:20s}: {before:5.1f}% → {after:5.1f}% (improved {improvement:+.1f}%)")

# ============================================================================
# SAVE
# ============================================================================

output_file = '../data/processed/factors_calculated_clean.csv'
print(f"\nSaving to {output_file}...")
df_clean.to_csv(output_file, index=False)
print(f"✓ Saved {len(df_clean):,} rows")

print("\n" + "=" * 80)
print("CLEANING COMPLETE")
print("=" * 80)
print("\nNext: Run filter_top1000.py on factors_calculated_clean.csv")
print("      (Will get top 1000 from clean data)")