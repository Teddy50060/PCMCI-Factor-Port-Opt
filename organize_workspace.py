"""
WORKSPACE ORGANIZATION SCRIPT
Run this in your project root: ~/Documents/pcmci-portopt/
"""

import os
import shutil

print("=" * 80)
print("ORGANIZING WORKSPACE")
print("=" * 80)

# Create directory structure
dirs_to_create = [
    'data/raw',
    'data/processed', 
    'data/results',
    'scripts',
    'analysis',
    'archive',
    'docs'
]

print("\nCreating directories...")
for dir_path in dirs_to_create:
    os.makedirs(dir_path, exist_ok=True)
    print(f"  ✓ {dir_path}")

# ============================================================================
# MOVE DATA FILES
# ============================================================================

print("\n" + "-" * 80)
print("ORGANIZING DATA FILES")
print("-" * 80)

data_moves = {
    # Raw data
    'wrds_clean.csv': 'data/raw/',
    'factor_data.csv': 'data/raw/',
    
    # Processed data
    'factors_calculated.csv': 'data/processed/',
    'factors_calculated_with_sector.csv': 'data/processed/',
    'factors_calculated_clean.csv': 'data/processed/',
    'top1000_clean_final.csv': 'data/processed/',
    'top1000_with_factors.csv': 'data/processed/',
    
    # Results
    'pcmci_results.csv': 'data/results/',
    'pcmci_significant_05.csv': 'data/results/',
    'pcmci_fundamental_only_FIXED.csv': 'data/results/',
    'pcmci_analysis_report.txt': 'data/results/',
    'pcmci_summary.txt': 'data/results/',
}

for filename, dest_dir in data_moves.items():
    if os.path.exists(filename):
        try:
            shutil.move(filename, dest_dir)
            print(f"  ✓ {filename} → {dest_dir}")
        except:
            print(f"  ✗ Failed to move {filename}")

# ============================================================================
# KEEP PIPELINE SCRIPTS IN data_prepare/
# ============================================================================

print("\n" + "-" * 80)
print("PIPELINE SCRIPTS (keeping in data_prepare/)")
print("-" * 80)

pipeline_scripts = [
    'calculate_factors.py',
    'add_sector.py', 
    'clean_data_smart.py',
    'filter_final_top1000.py',
    'run_pcmci_batch.py'
]

print("Pipeline scripts stay in data_prepare/:")
for script in pipeline_scripts:
    if os.path.exists(f'data_prepare/{script}'):
        print(f"  ✓ data_prepare/{script}")

# ============================================================================
# MOVE ANALYSIS SCRIPTS
# ============================================================================

print("\n" + "-" * 80)
print("ORGANIZING ANALYSIS SCRIPTS")
print("-" * 80)

analysis_moves = {
    'analyze_causality.py': 'analysis/',
    'analyze_fixed_momentum.py': 'analysis/',
    'analyze_pvalues.py': 'analysis/',
    'analyze_significant.py': 'analysis/',
    'check_overlap.py': 'analysis/',
    'check_momentum_overlap.py': 'analysis/',
}

for filename, dest_dir in analysis_moves.items():
    if os.path.exists(filename):
        try:
            shutil.move(filename, dest_dir)
            print(f"  ✓ {filename} → {dest_dir}")
        except:
            pass

# ============================================================================
# ARCHIVE OLD/TEST FILES
# ============================================================================

print("\n" + "-" * 80)
print("ARCHIVING TEST FILES")
print("-" * 80)

archive_patterns = [
    'test_*.py',
    'test_*.csv',
    'tmp_*.py',
    'diag_*.py',
    'pcmci_checkpoint.csv',
    'pcmci_full_*.csv',
    'pcmci_proper_*.csv',
    'fix_momentum.py',  # Already used, can archive
]

import glob
for pattern in archive_patterns:
    for filepath in glob.glob(pattern):
        try:
            shutil.move(filepath, 'archive/')
            print(f"  ✓ {filepath} → archive/")
        except:
            pass

# ============================================================================
# DELETE UNNECESSARY FILES
# ============================================================================

print("\n" + "-" * 80)
print("CLEANING UP")
print("-" * 80)

files_to_delete = [
    'pcmci_checkpoint.csv.progress',
    'causal_modeling_inputs.json',
    'pcmci_progress.py',
]

for filename in files_to_delete:
    if os.path.exists(filename):
        try:
            os.remove(filename)
            print(f"  ✓ Deleted {filename}")
        except:
            pass

# ============================================================================
# CREATE README
# ============================================================================

print("\n" + "-" * 80)
print("CREATING README")
print("-" * 80)

readme_content = """# Causal Factor Investing with PCMCI

Testing quarterly fundamental factors for causal relationships with stock returns.

## Pipeline

```bash
cd data_prepare

# Run all steps
python calculate_factors.py          # Step 1: Calculate 22 factors
python add_sector.py                 # Step 2: Add GICS sectors
python clean_data_smart.py           # Step 3: Smart cleaning
python filter_final_top1000.py       # Step 4: Filter top 1000
python run_pcmci_batch.py            # Step 5: PCMCI causality test
```

## Results

- **4,232 significant causal relationships** (p<0.05)
- **641 stocks** with causality
- **Momentum fixed:** No overlap with quarterly_return
- **Top factors:** ROA, ROE, P/S ratio, P/B ratio, margins

## Directory Structure

```
data/raw/           - Original WRDS data
data/processed/     - Cleaned data with factors
data/results/       - PCMCI outputs
data_prepare/       - Pipeline scripts
analysis/           - Analysis scripts
archive/            - Old test files
```

## Dependencies

```bash
pip install pandas numpy tigramite matplotlib
```
"""

with open('README.md', 'w') as f:
    f.write(readme_content)
print("  ✓ Created README.md")

# ============================================================================
# SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("ORGANIZATION COMPLETE!")
print("=" * 80)

print("\nNew structure:")
print("""
pcmci-portopt/
├── README.md                      ← Overview
├── data/
│   ├── raw/                       ← wrds_clean.csv
│   ├── processed/                 ← factors_calculated*.csv, top1000*.csv
│   └── results/                   ← pcmci_results.csv
├── data_prepare/                  ← Pipeline scripts
│   ├── calculate_factors.py
│   ├── add_sector.py
│   ├── clean_data_smart.py
│   ├── filter_final_top1000.py
│   └── run_pcmci_batch.py
├── analysis/                      ← Analysis scripts
└── archive/                       ← Old test files
""")

print("\n" + "=" * 80)
print("✓ Workspace organized!")
print("=" * 80)