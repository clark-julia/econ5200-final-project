
import streamlit as st
import json
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

st.set_page_config(page_title="Philadelphia Sweetened Beverage Tax", layout="wide")
st.title("Did Philadelphia's sweetened beverage tax cut how much people buy?")
st.markdown("How much did the 1.5 cent per ounce tax change what people bought? "
            "Made for the city, which is deciding whether to keep or change it.")

@st.cache_resource
def load_results():
    return json.load(open("results.json"))

r = load_results()
RATE0 = r["tax_rate_cents_per_oz"]

# --- Inputs ---
st.sidebar.header("Play with the numbers")
rate = st.sidebar.slider(
    "Tax rate (cents per ounce)", 0.5, 3.0, RATE0, 0.25,
    help="We only have data for 1.5 cents. Other rates assume the effect scales up or down "
         "in a straight line, which is a guess.")

bias_pct = st.sidebar.slider(
    "How much of the estimate might not be from the tax?", -100, 100, 0, 5, format="%d%%",
    help="0% = trust the estimate. 50% = assume half of the drop is something else. "
         "100% = assume the tax did nothing. Negative = the tax did more than the estimate shows.")
bias = bias_pct / 100

city_share = st.sidebar.slider(
    "How much of the area's sweetened beverage sales happen inside Philadelphia?", 0.10, 1.00, 1.00, 0.05,
    format="%.2f")
target = st.sidebar.slider("How big a drop would count as a win? (%)", 1, 30, 10, 1)

def pct(x):
    return np.exp(x) - 1

# --- Prediction with an interval ---
k = rate / RATE0
thr = np.log(1 - target / 100)
pred = r["estimate"] * (1 - bias) * k
se = r["se"] * k
se_pl = r["se_placebo"] * k
lo, hi = pred - r["t_crit_cluster"] * se, pred + r["t_crit_cluster"] * se
plo, phi = pred - r["t_crit_placebo"] * se_pl, pred + r["t_crit_placebo"] * se_pl

c1, c2, c3 = st.columns(3)
c1.metric("Change in sweetened beverage sales (whole metro)", f"{pct(pred):+.1%}")
c2.metric("Likely range", f"{pct(lo):+.1%} to {pct(hi):+.1%}")
c3.metric("Wider range (more cautious)", f"{pct(plo):+.1%} to {pct(phi):+.1%}")

st.markdown(f"At **{rate:g} cents per ounce**, and assuming **{bias:.0%}** of the estimate isn't really from the tax, "
            f"our best guess is a **{pct(pred):+.1%}** change in sales. A drop of {target}% or more is "
            f"**{'reached' if pred <= thr else 'not reached'}** by the best guess. "
            f"Zero change is {'inside' if lo <= 0 <= hi else 'outside'} the likely range.")

if city_share < 1:
    pred_c, se_c = pred / city_share, se / city_share
    st.info(f"**Inside Philadelphia only.** If the city is {city_share:.0%} of the area's soda sales and "
            f"the suburbs didn't change, the change inside the city is about **{pct(pred_c):+.1%}** "
            f"(likely range {pct(pred_c - r['t_crit_cluster'] * se_c):+.1%} to "
            f"{pct(pred_c + r['t_crit_cluster'] * se_c):+.1%}). "
            f"That share is your guess, not something the data measured. If people shop just outside the "
            f"city to avoid the tax, the true change in the city is even bigger than this.")

st.caption(
    f"The ranges come from the estimate plus or minus normal noise in the data (standard error "
    f"{r['se']:.3f} for the likely range, {r['se_placebo']:.3f} for the wider one, which is wider because "
    "only one city had the tax). They don't cover hidden problems, which is what the slider is for. "
    f"Something hidden that explains {r['robustness_value']:.1%} of what's left in both the tax and "
    "sales would be enough to wipe out the estimate."
)

# --- A figure that moves with the inputs ---
grid = np.linspace(-1.0, 1.0, 81)
preds = r["estimate"] * (1 - grid) * k

fig, ax = plt.subplots(figsize=(7, 4))
ax.fill_between(grid, pct(preds - r["t_crit_placebo"] * se_pl), pct(preds + r["t_crit_placebo"] * se_pl),
                alpha=0.1, color="tab:blue", label="Wider range (more cautious)")
ax.fill_between(grid, pct(preds - r["t_crit_cluster"] * se), pct(preds + r["t_crit_cluster"] * se),
                alpha=0.25, color="tab:blue", label="Likely range")
ax.plot(grid, pct(preds), color="tab:blue", label="Best guess")
ax.axvline(bias, ls="--", color="red")
ax.axhline(0, ls=":", color="grey")
ax.axhline(pct(thr), ls="--", color="darkorange", label=f"{target}% drop (your goal)")
ax.yaxis.set_major_formatter(PercentFormatter(1.0))
ax.xaxis.set_major_formatter(PercentFormatter(1.0))
ax.set_xlabel("Portion of the estimate due to other factors")
ax.set_ylabel("Change in sweetened beverage sales (whole metro)")
ax.legend(fontsize=8)
st.pyplot(fig)
