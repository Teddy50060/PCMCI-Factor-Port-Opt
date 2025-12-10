import pandas as pd

print("=" * 80)
print("FILTER TO TOP 1000 (CLEAN DATA)")
print("=" * 80)

# Load clean data
df = pd.read_csv('../data/processed/factors_calculated_clean.csv', parse_dates=['datadate'])
print(f"\nLoaded: {len(df):,} rows, {df['gvkey'].nunique():,} companies")

# Calculate average market cap per company
print("\nCalculating average market cap...")
avg_market_cap = df.groupby('gvkey')['market_cap'].mean().sort_values(ascending=False)

# Select top 1000
top1000_gvkeys = avg_market_cap.head(1000).index
df_top1000 = df[df['gvkey'].isin(top1000_gvkeys)].copy()

print(f"\nTop 1000 companies:")
print(f"  Companies: {df_top1000['gvkey'].nunique():,}")
print(f"  Rows: {len(df_top1000):,}")
print(f"  Avg quarters per company: {len(df_top1000)/df_top1000['gvkey'].nunique():.1f}")

# Check sector distribution
print(f"\nSector distribution (Top 1000):")
sector_dist = df_top1000.groupby('sector')['gvkey'].nunique().sort_values(ascending=False)
for sector, count in sector_dist.items():
    pct = count / 1000 * 100
    print(f"  {sector:30s}: {count:4d} ({pct:5.1f}%)")

# Check data completeness
print(f"\nData completeness check:")
key_factors = ['market_cap', 'pb_ratio', 'roe', 'momentum_12m', 'quarterly_return']
for factor in key_factors:
    if factor in df_top1000.columns:
        missing_pct = df_top1000[factor].isna().sum() / len(df_top1000) * 100
        print(f"  {factor:20s}: {100-missing_pct:5.1f}% complete")

# Save
output_file = '../data/processed/top1000_clean_final.csv'
print(f"\nSaving to {output_file}...")
df_top1000.to_csv(output_file, index=False)
print(f"✓ Saved {len(df_top1000):,} rows")

print("\n" + "=" * 80)
print("READY FOR PCMCI")
print("=" * 80)
print("\nNext: python run_pcmci_batch.py")