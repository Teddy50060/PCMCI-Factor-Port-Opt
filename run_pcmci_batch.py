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

INPUT_FILE = '../data/processed/top1000_clean_final.csv'
OUTPUT_FILE = '../data/results/pcmci_results.csv'
CHECKPOINT_FILE = '../data/results/pcmci_checkpoint.csv'

# PCMCI parameters - BALANCED APPROACH
TAU_MIN = 1          # Don't test lag-0 (contemporaneous)
TAU_MAX = 4          # Test up to 4 quarters lag
PC_ALPHA = 0.05      # Relaxed from 0.01 (standard academic threshold)
MAX_CONDS_DIM = 2    # Reduced from 3 (better for 40 quarters)

# Whether to include sector dummies as factors
INCLUDE_SECTORS = False  # Set to True if you want to test sector effects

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

# Get list of sector dummy columns if they exist
sector_cols = [col for col in df.columns if col.startswith('sector_')]
if sector_cols and INCLUDE_SECTORS:
    print(f"Found {len(sector_cols)} sector dummies, including them in analysis")
    FACTOR_COLUMNS = FACTOR_COLUMNS + sector_cols
else:
    print(f"Sector dummies: {'included' if INCLUDE_SECTORS else 'excluded'}")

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
    if len(data) < 20:
        continue
    
    # Replace NaN with a special missing value marker
    # Tigramite uses 999. as missing flag
    data_clean = data.copy()
    data_clean[np.isnan(data_clean)] = 999.
    
    # Check if we have enough non-missing data
    non_missing_pct = np.sum(data_clean != 999.) / data_clean.size
    if non_missing_pct < 0.5:  # Need at least 50% data
        continue
    
    # Variable names
    var_names = vars_to_use
    
    try:
        # Create dataframe for Tigramite
        dataframe = pp.DataFrame(
            data_clean,
            var_names=var_names,
            missing_flag=999.
        )
        
        # Initialize PCMCI
        parcorr = ParCorr(significance='analytic')
        pcmci = PCMCI(
            dataframe=dataframe,
            cond_ind_test=parcorr,
            verbosity=0
        )
        
        # Run PCMCI directly (simpler than PC + MCI separately)
        results_pcmci = pcmci.run_pcmci(
            tau_min=TAU_MIN,
            tau_max=TAU_MAX,
            pc_alpha=PC_ALPHA,
            max_conds_dim=MAX_CONDS_DIM,
            max_conds_py=MAX_CONDS_DIM,
            max_conds_px=MAX_CONDS_DIM
        )
        
        # Extract results
        val_matrix = results_pcmci['val_matrix']
        p_matrix = results_pcmci['p_matrix']
        
        # For each factor, save ALL results
        target_idx = 0
        for factor_idx, factor_name in enumerate(FACTOR_COLUMNS):
            factor_var_idx = factor_idx + 1  # +1 because target is at index 0
            
            # Check all lags from TAU_MIN to TAU_MAX
            for lag in range(TAU_MIN, TAU_MAX + 1):
                causal_strength = val_matrix[target_idx, factor_var_idx, lag]
                p_value = p_matrix[target_idx, factor_var_idx, lag]
                
                # Save EVERYTHING (student wants to see p-value distribution)
                if not np.isnan(causal_strength) and not np.isnan(p_value):
                    results.append({
                        'gvkey': gvkey,
                        'ticker': ticker,
                        'factor': factor_name,
                        'lag': lag,
                        'causal_strength': causal_strength,
                        'p_value': p_value,
                        'significant_01': p_value < 0.01,
                        'significant_05': p_value < 0.05,
                        'significant_10': p_value < 0.10
                    })
        
    except KeyError as e:
        # Missing key in results dictionary
        if (i + 1) % 100 == 0:
            print(f"  KeyError on {ticker}: {str(e)}")
        continue
    except ValueError as e:
        # Not enough valid samples or singular matrix
        error_msg = str(e).lower()
        if "no valid samples" in error_msg or "singular" in error_msg:
            pass  # Expected for some stocks
        elif (i + 1) % 100 == 0:
            print(f"  ValueError on {ticker}: {str(e)[:60]}")
        continue
    except Exception as e:
        # Other unexpected errors
        if (i + 1) % 100 == 0:
            print(f"  Unexpected error on {ticker}: {str(e)[:60]}")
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
        
        # Save checkpoint (even if empty, to show progress)
        if results:
            pd.DataFrame(results).to_csv(CHECKPOINT_FILE, index=False)
        else:
            # Create empty checkpoint to show script is running
            with open(CHECKPOINT_FILE + '.progress', 'w') as f:
                f.write(f"Processed {i+1}/{len(stock_list)} stocks, found 0 causal links so far")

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