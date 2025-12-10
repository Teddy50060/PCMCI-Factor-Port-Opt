import pandas as pd

print("=" * 80)
print("CHECK MOMENTUM vs QUARTERLY_RETURN OVERLAP")
print("=" * 80)

# Simulate the calculation
dates = pd.date_range('2020-01-01', periods=10, freq='QE')
prices = [100, 105, 110, 115, 120, 125, 130, 135, 140, 145]

df = pd.DataFrame({'date': dates, 'price': prices})
df['quarterly_return'] = df['price'].pct_change(1)
df['momentum_6m'] = df['price'].pct_change(2)
df['momentum_12m'] = df['price'].pct_change(4)

print("\nExample calculation:")
print(df[['date', 'price', 'quarterly_return', 'momentum_6m', 'momentum_12m']])

print("\n" + "=" * 80)
print("INTERPRETATION")
print("=" * 80)

print("""
At Q5 (2021-03-31):
  quarterly_return = (120-115)/115 = 4.35%
    → Return from Q4 to Q5 (current quarter)
  
  momentum_6m = (120-110)/110 = 9.09%
    → Return from Q3 to Q5 (last 2 quarters, INCLUDING current)
  
  momentum_12m = (120-100)/100 = 20.00%
    → Return from Q1 to Q5 (last 4 quarters, INCLUDING current)

""")

print("=" * 80)
print("THE OVERLAP ISSUE")
print("=" * 80)

print("""
When PCMCI tests: momentum_6m[t-1] → quarterly_return[t]

At time t:
  quarterly_return[t] = (P[t] - P[t-1]) / P[t-1]
    → Measures Q(t-1) to Q(t)

  momentum_6m[t-1] = (P[t-1] - P[t-3]) / P[t-3]
    → Measured at Q(t-1), covers Q(t-3) to Q(t-1)

Overlap: momentum_6m[t-1] uses P[t-1]
         quarterly_return[t] also uses P[t-1]

✗ SHARED DATA POINT → Mathematical correlation!
""")

print("=" * 80)
print("FOR momentum_12m[t-1] → quarterly_return[t]")
print("=" * 80)

print("""
At time t:
  quarterly_return[t] uses P[t-1] and P[t]
  momentum_12m[t-1] = (P[t-1] - P[t-5]) / P[t-5]
  
Overlap: Both use P[t-1] → STILL overlapping!
""")

print("=" * 80)
print("VERDICT")
print("=" * 80)

print("""
✗ momentum_6m and momentum_12m OVERLAP with quarterly_return
  → They share the same price point P[t-1]
  → High correlation is MECHANICAL, not causal
  → Should be EXCLUDED from causal analysis

To fix, we need:
  momentum_6m_proper = Return from t-3 to t-1 (skip current quarter)
  momentum_12m_proper = Return from t-5 to t-1 (skip current quarter)

Or just EXCLUDE momentum from the analysis entirely.
""")

print("=" * 80)