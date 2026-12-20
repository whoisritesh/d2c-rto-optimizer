import sqlite3
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Prepaid vs. COD Margin & RTO Optimizer", layout="wide")

@st.cache_data
def load_benchmarks():
    conn = sqlite3.connect("data/rto_scenarios.db")
    df = pd.read_sql_query("SELECT * FROM rto_benchmarks", conn)
    conn.close()
    return df

bench_df = load_benchmarks()

st.title("Prepaid vs. COD Margin & RTO Optimizer")
st.caption("Indian D2C Unit Economics & RTO Leakage Simulator — Finding the break-even prepaid discount")

c1, c2, c3, c4 = st.columns(4)
aov = c1.slider("Order AOV (₹)", 399, 2499, 699, step=50)
cogs = c2.slider("COGS / Product Cost (₹)", 100, 1200, 210, step=10)
cac = c3.slider("Blended CAC per Order (₹)", 50, 500, 180, step=10)
monthly_orders = c4.slider("Monthly Orders", 1000, 50000, 10000, step=1000)

c5, c6, c7, c8 = st.columns(4)
prepaid_share = c5.slider("Prepaid Share (%)", 10, 95, 45, step=5)
prepaid_disc = c6.slider("Prepaid Discount (%)", 0, 20, 10, step=1)
cod_rto_rate = c7.slider("COD RTO Rate (%)", 5, 45, 26, step=1)
fwd_ship = c8.slider("Forward Shipping (₹)", 40, 120, 65, step=5)
rev_ship = 95

def calc_cm(p_share_pct, p_disc_pct, rto_pct):
    p_share = p_share_pct / 100.0
    cod_share = 1.0 - p_share
    rto = rto_pct / 100.0
    disc = p_disc_pct / 100.0

    cm_prepaid = (aov * (1.0 - disc)) - cogs - fwd_ship - cac
    cod_delivered_cm = aov - cogs - fwd_ship - cac
    cod_rto_cm = -fwd_ship - rev_ship - cac
    cm_cod = (1.0 - rto) * cod_delivered_cm + rto * cod_rto_cm
    blended_cm = p_share * cm_prepaid + cod_share * cm_cod
    return cm_prepaid, cm_cod, blended_cm

cm_p, cm_c, blended_cm = calc_cm(prepaid_share, prepaid_disc, cod_rto_rate)
rto_orders = int(monthly_orders * (1 - prepaid_share / 100.0) * (cod_rto_rate / 100.0))
monthly_rto_loss_lakhs = (rto_orders * (fwd_ship + rev_ship)) / 1e5
breakeven_disc = max(0.0, (1.0 - (cm_c + cogs + fwd_ship + cac) / aov) * 100.0)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Prepaid CM / Order", f"₹{cm_p:.0f}")
k2.metric("COD Blended CM / Order", f"₹{cm_c:.0f}")
k3.metric("Overall CM / Order", f"₹{blended_cm:.0f}")
k4.metric("Break-Even Prepaid Disc.", f"{breakeven_disc:.1f}%", f"RTO Loss: ₹{monthly_rto_loss_lakhs:.2f} L/mo")

disc_range = np.arange(0, 21, 1)
cm_curve = [calc_cm(prepaid_share, d, cod_rto_rate)[2] for d in disc_range]
fig = go.Figure()
fig.add_trace(go.Scatter(x=disc_range, y=cm_curve, mode="lines+markers", name="Blended CM / Order (₹)"))
fig.add_vline(x=breakeven_disc, line_dash="dash", line_color="#22c55e", annotation_text=f"Break-even: {breakeven_disc:.1f}%")
fig.add_vline(x=prepaid_disc, line_dash="dot", line_color="#ef4444", annotation_text=f"Current: {prepaid_disc}%")
fig.update_layout(
    title="Net Contribution Margin vs. Prepaid Discount (%)",
    xaxis_title="Prepaid Discount (%)",
    yaxis_title="Blended Contribution Margin per Order (₹)",
    height=380,
)
st.plotly_chart(fig, use_container_width=True)

st.subheader("Saved SQLite Benchmark Scenarios")
st.dataframe(bench_df, use_container_width=True, hide_index=True)
