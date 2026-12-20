import os
import sqlite3
import pandas as pd

os.makedirs("data", exist_ok=True)
conn = sqlite3.connect("data/rto_scenarios.db")

benchmarks = pd.DataFrame([
    ("Baseline (10% Prepaid Off)", 45, 10, 26, 699, 210, 65, 95, 180),
    ("Aggressive Prepaid Push (15% Off)", 65, 15, 22, 699, 210, 65, 95, 180),
    ("Balanced (8% Off + WhatsApp Confirm)", 58, 8, 18, 699, 210, 65, 95, 180),
], columns=[
    "scenario", "prepaid_share_pct", "prepaid_discount_pct", "cod_rto_rate_pct",
    "aov_inr", "cogs_inr", "fwd_shipping_inr", "rev_shipping_inr", "cac_inr"
])
benchmarks.to_sql("rto_benchmarks", conn, if_exists="replace", index=False)
conn.close()
print("Generated data/rto_scenarios.db")
