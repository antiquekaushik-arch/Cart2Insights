import pandas as pd
from scipy.stats import chi2_contingency
from database import run_query

query = """
SELECT DISTINCT
    o.order_id,
    p.payment_type,
    o.order_status
FROM public.orders AS o
INNER JOIN public.payments AS p
    ON o.order_id = p.order_id
WHERE p.payment_type IS NOT NULL;
"""

df = run_query(query)

# Keep single-payment-method orders
method_counts = df.groupby("order_id")[
    "payment_type"
].transform("nunique")

df = df[method_counts == 1].copy()

# Exclude undefined payment methods
df = df[df["payment_type"] != "not_defined"].copy()

# Group order outcomes
df["delivery_status"] = df["order_status"].apply(
    lambda x: "Delivered"
    if x == "delivered"
    else "Not Delivered"
)

# Contingency table
table = pd.crosstab(
    df["payment_type"],
    df["delivery_status"]
)

# Chi-Square test
chi2, p_value, dof, expected = chi2_contingency(table)

below_five = (expected < 5).mean() * 100

valid = expected.min() >= 1 and below_five <= 20

print("FINAL CHI-SQUARE ANALYSIS")
print("--------------------------------")

print("\nContingency Table:")
print(table.to_string())

print("\nTotal Orders:", len(df))
print("Chi-Square Statistic:", round(chi2, 4))
print("P-Value:", p_value)
print("Degrees of Freedom:", dof)

print("\nMinimum Expected Frequency:",
      round(expected.min(), 4))

print("Expected Counts Below 5 (%):",
      round(below_five, 2))

print("Assumption Validation:",
      "PASSED" if valid else "FAILED")

if not valid:
    print("Statistical assumptions not satisfied.")

elif p_value < 0.05:
    print("Reject the Null Hypothesis")
    print("Significant association found.")

else:
    print("Fail to Reject the Null Hypothesis")
    print("No significant association found.")