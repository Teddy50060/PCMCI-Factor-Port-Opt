import pandas as pd
import numpy as np
from tigramite import data_processing as pp
from tigramite.pcmci import PCMCI
from tigramite.independence_tests.parcorr import ParCorr
import time
import warnings
warnings.filterwarnings('ignore')

print("=" * 80)
print("STEP 4: PCMCI CAUSALITY TESTING")
print("=" * 80)

# ============================================================================
# CONFIGURATION
# ============================================================================

INPUT_FILE = 'top1000_with_factors.csv'
OUTPUT_FILE = 'pcmci_results.csv'
CHECKPOINT_FILE = 'pcmci_checkpoint.csv'

# PCMCI parameters
TAU_MAX = 4          # Test up to 4 quarters lag
PC_ALPHA = 0.01      # Strict significance (you chose this)
MAX_CONDS_DIM = 3    # Conditioning set size

# Factors to test
FACTOR_COLUMNS = [
    'pb_ratio', 'bm_ratio', 'pe_ratio', 'ps_ratio',
    'roe', 'roa', 'gross_margin', 'operating_margin', 'net_margin',
    'asset_growth', 'inventory_growth', 'capex_to_assets',
    'debt_to_equity', 'lt_debt_ratio',
    'current_ratio', 'cash_to_assets', 'earnings_quality',
    'log_market_cap',
    'momentum_12m', 'momentum_6m'
]

TARGET = 'quarterly_return'

# ============================================================================
# LOAD DATA
# ============================================================================

print("\nLoading data...")
df = pd.read_csv(INPUT_FILE, parse_dates=['datadate'])
print(f"Loaded: {len(df):,} rows, {df['gvkey'].nunique():,} stocks")

# Get list of stocks
stock_list = df['gvkey'].unique()
print(f"Will test causality on {len(stock_list):,} stocks")

# ============================================================================
# RUN PCMCI ON EACH STOCK
# ============================================================================

print("\n" + "=" * 80)
print("RUNNING PCMCI (This will take several hours)")
print("=" * 80)
print(f"Parameters: tau_max={TAU_MAX}, pc_alpha={PC_ALPHA}")
print(f"Testing {len(FACTOR_COLUMNS)} factors → {TARGET}")

results = []
start_time = time.time()

for i, gvkey in enumerate(stock_list):
    
    # Get data for this stock
    stock_data = df[df['gvkey'] == gvkey].sort_values('datadate')
    ticker = stock_data['tic'].iloc[0]
    
    # Select variables: target + factors
    vars_to_use = [TARGET] + FACTOR_COLUMNS
    data = stock_data[vars_to_use].values
    
    # Check for sufficient data
    if len(data) < 20 or np.isnan(data).all():
        continue
    
    # Variable names
    var_names = vars_to_use
    
    try:
        # Create dataframe for Tigramite
        dataframe = pp.DataFrame(
            data,
            var_names=var_names,
            missing_flag=999.  # Mark missing values
        )
        
        # Initialize PCMCI
        parcorr = ParCorr(significance='analytic')
        pcmci = PCMCI(
            dataframe=dataframe,
            cond_ind_test=parcorr,
            verbosity=0
        )
        
        # Run PC algorithm
        results_pc = pcmci.run_pc_stable(
            tau_max=TAU_MAX,
            pc_alpha=PC_ALPHA,
            max_conds_dim=MAX_CONDS_DIM
        )
        
        # Run MCI
        results_mci = pcmci.run_mci(
            selected_links=results_pc['graph'],
            tau_max=TAU_MAX,
            max_conds_dim=MAX_CONDS_DIM
        )
        
        # Extract results for target variable (index 0 = quarterly_return)
        target_idx = 0
        val_matrix = results_mci['val_matrix']
        p_matrix = results_mci['p_matrix']
        
        # For each factor, check if it causally affects returns
        for factor_idx, factor_name in enumerate(FACTOR_COLUMNS):
            factor_var_idx = factor_idx + 1  # +1 because target is at index 0
            
            # Check all lags
            for lag in range(1, TAU_MAX + 1):
                causal_strength = val_matrix[target_idx, factor_var_idx, lag]
                p_value = p_matrix[target_idx, factor_var_idx, lag]
                
                # Only save if significant
                if p_value < PC_ALPHA and not np.isnan(causal_strength):
                    results.append({
                        'gvkey': gvkey,
                        'ticker': ticker,
                        'factor': factor_name,
                        'lag': lag,
                        'causal_strength': causal_strength,
                        'p_value': p_value
                    })
        
    except Exception as e:
        print(f"  Error on {ticker} (gvkey={gvkey}): {str(e)[:50]}")
        continue
    
    # Progress update
    if (i + 1) % 50 == 0:
        elapsed = time.time() - start_time
        per_stock = elapsed / (i + 1)
        remaining = per_stock * (len(stock_list) - i - 1)
        print(f"  Progress: {i+1:4d}/{len(stock_list)} stocks " +
              f"({(i+1)/len(stock_list)*100:5.1f}%) | " +
              f"Elapsed: {elapsed/60:.1f}min | " +
              f"Remaining: ~{remaining/60:.1f}min | " +
              f"Found {len(results)} causal links so far")
        
        # Save checkpoint
        if results:
            pd.DataFrame(results).to_csv(CHECKPOINT_FILE, index=False)

# ============================================================================
# SAVE RESULTS
# ============================================================================

print("\n" + "=" * 80)
print("PCMCI COMPLETE")
print("=" * 80)

total_time = time.time() - start_time
print(f"\nTotal time: {total_time/60:.1f} minutes ({total_time/3600:.2f} hours)")
print(f"Average per stock: {total_time/len(stock_list):.1f} seconds")

if results:
    df_results = pd.DataFrame(results)
    df_results.to_csv(OUTPUT_FILE, index=False)
    print(f"\n✓ Saved {len(df_results)} causal relationships to {OUTPUT_FILE}")
    
    # Quick summary
    print(f"\nQuick summary:")
    print(f"  Stocks with at least 1 causal factor: {df_results['gvkey'].nunique()}")
    print(f"  Total causal links found: {len(df_results)}")
    print(f"  Average causal strength: {df_results['causal_strength'].mean():.3f}")
    print(f"  \nTop 5 most common causal factors:")
    print(df_results['factor'].value_counts().head())
    
else:
    print("\n✗ No significant causal relationships found")
    print("  This could mean:")
    print("    1. Market is very efficient (factors already priced in)")
    print("    2. PC_ALPHA=0.01 is too strict (try 0.05)")
    print("    3. Sample size still too small (37 quarters borderline)")

print("\n" + "=" * 80)
print("Next: Run analyze_causality.py to visualize results")
print("=" * 80)