import pandas as pd
import numpy as np
from tigramite import data_processing as pp
from tigramite.pcmci import PCMCI
from tigramite.independence_tests.parcorr import ParCorr

print("=" * 80)
print("SOLUTION: USE run_pcmci() TO TEST ALL FACTORS")
print("=" * 80)

# Load data
df = pd.read_csv('top1000_clean_final.csv', parse_dates=['datadate'])
gvkey = df['gvkey'].iloc[0]
stock_data = df[df['gvkey'] == gvkey].sort_values('datadate')
ticker = stock_data['tic'].iloc[0]

print(f"\nStock: {ticker}, Quarters: {len(stock_data)}")

# BALANCED parameters
TAU_MAX = 4
PC_ALPHA = 0.1  # Relaxed from 0.01
TARGET = 'quarterly_return'

FACTOR_COLUMNS = [
    'pb_ratio', 'bm_ratio', 'pe_ratio', 'ps_ratio',
    'roe', 'roa', 'gross_margin', 'operating_margin', 'net_margin',
    'asset_growth', 'inventory_growth', 'capex_to_assets',
    'debt_to_equity', 'lt_debt_ratio',
    'current_ratio', 'cash_to_assets', 'earnings_quality',
    'log_market_cap',
    'momentum_12m', 'momentum_6m'
]

vars_to_use = [TARGET] + FACTOR_COLUMNS
data = stock_data[vars_to_use].values
data_clean = data.copy()
data_clean[np.isnan(data_clean)] = 999.

print(f"Testing ALL {len(FACTOR_COLUMNS)} factors × {TAU_MAX} lags = {len(FACTOR_COLUMNS)*TAU_MAX} relationships")
print(f"Parameters: TAU_MAX={TAU_MAX}, PC_ALPHA={PC_ALPHA}")

# Create PCMCI
dataframe = pp.DataFrame(data_clean, var_names=vars_to_use, missing_flag=999.)
parcorr = ParCorr(significance='analytic')
pcmci = PCMCI(dataframe=dataframe, cond_ind_test=parcorr, verbosity=0)

# Run FULL PCMCI - tests everything!
print("\nRunning run_pcmci()...")
results = pcmci.run_pcmci(
    tau_min=1,
    tau_max=TAU_MAX,
    pc_alpha=PC_ALPHA
)

val_matrix = results['val_matrix']
p_matrix = results['p_matrix']

print("✓ Completed")

# Extract results
print("\n" + "=" * 80)
print("RESULTS")
print("=" * 80)

all_results = []
for factor_idx, factor_name in enumerate(FACTOR_COLUMNS):
    factor_var_idx = factor_idx + 1
    
    for lag in range(1, TAU_MAX + 1):
        causal_strength = val_matrix[0, factor_var_idx, lag]
        p_value = p_matrix[0, factor_var_idx, lag]
        
        if not np.isnan(causal_strength) and not np.isnan(p_value):
            all_results.append({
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

df_res = pd.DataFrame(all_results)

print(f"\nTotal tests: {len(df_res)}")
print(f"Significant at p<0.01: {df_res['significant_01'].sum()}")
print(f"Significant at p<0.05: {df_res['significant_05'].sum()}")  
print(f"Significant at p<0.10: {df_res['significant_10'].sum()}")

print(f"\nP-value distribution:")
for threshold in [0.01, 0.05, 0.10, 0.20]:
    count = (df_res['p_value'] < threshold).sum()
    pct = count / len(df_res) * 100
    print(f"  p < {threshold:5.2f}: {count:3d} / {len(df_res)} ({pct:5.1f}%)")

# Show significant ones
sig = df_res[df_res['p_value'] < 0.05].sort_values('p_value')
if len(sig) > 0:
    print(f"\n✓ SIGNIFICANT RELATIONSHIPS (p<0.05):")
    print(f"\n{'Factor':<20} {'Lag':>4} {'Strength':>10} {'P-value':>10}")
    print("-" * 50)
    for _, row in sig.iterrows():
        print(f"{row['factor']:<20} {row['lag']:>4} {row['causal_strength']:>10.4f} {row['p_value']:>10.6f}")
else:
    print(f"\n✗ NO significant relationships at p<0.05")
    
    # Show best 10
    print(f"\nBest 10 by p-value:")
    best = df_res.nsmallest(10, 'p_value')
    for _, row in best.iterrows():
        print(f"  {row['factor']:<20} lag-{row['lag']}: p={row['p_value']:.4f}, strength={row['causal_strength']:.4f}")

df_res.to_csv(f'pcmci_full_{ticker}.csv', index=False)
print(f"\n✓ Saved to pcmci_full_{ticker}.csv")

print("\n" + "=" * 80)