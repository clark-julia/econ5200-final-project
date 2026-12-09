import json

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

st.set_page_config(page_title="Philadelphia Sweetened Beverage Tax", layout="wide")
st.title("Does Philadelphia's sweetened beverage tax reduce the volume of taxed beverages bought?")
st.markdown("Estimates how much the 1.5 cents per ounce tax changed taxed-beverage volume, "
            "for the city of Philadelphia deciding whether to keep or change it.")
st.warning("Read this as suggestive only. With one treated metro and 12 post-tax months, fake tax dates and an "
           "untaxed category (milk drinks) produce changes as large as this estimate. The data cover the whole "
           "Philadelphia metro, not just the city where the tax applies.")

# --- Load once, not on every rerun -------------------------------
@st.cache_resource
def load_results():
    return json.load(open("results.json"))

r = load_results()
RATE0 = r["tax_rate_cents_per_oz"]       # the only tax rate in the data

# --- Inputs ------------------------------------------------------
st.sidebar.header("Scenario")
rate = st.sidebar.slider("Tax rate (cents per ounce)", 0.5, 3.0, RATE0, 0.25,
                         help=f"The data only contain {RATE0:g} cents per ounce. Any other value is an "
                              "extrapolation that assumes the effect is proportional to the rate.")
bias = st.sidebar.slider("Hidden bias you are willing to assume (share of the estimate)", -1.0, 1.0, 0.0, 0.05,
                         help="0 trusts the design. 0.5 assumes half the estimate is confounding. "
                              "Negative values assume the true effect is larger than the estimate.")
city_share = st.sidebar.slider("Share of metro volume bought inside city limits", 0.10, 1.00, 1.00, 0.05,
                               help="The data are metro-wide but the tax applies only in the city. 1.00 reports the "
                                    "metro-wide change as measured. Lower values show what the same metro change "
                                    "would mean inside the city if suburban purchases did not change.")
target = st.sidebar.slider("Fall in volume you would call a success (%)", 1, 30, 10, 1,
                           help="The Part 2 decision rule is a 10% fall.")

def pct(x):
    return np.exp(x) - 1          # log points -> percent change in volume

# --- Prediction with an interval ---------------------------------
k = rate / RATE0                  # linear scaling of the effect with the tax rate
thr = np.log(1 - target / 100)    # the chosen fall, in log points
pred = r["estimate"] * (1 - bias) * k
se = r["se"] * k                  # from results.json — measured, not guessed
se_pl = r["se_placebo"] * k       # placebo-based SE, from results.json
lo, hi = pred - r["t_crit_cluster"] * se, pred + r["t_crit_cluster"] * se
plo, phi = pred - r["t_crit_placebo"] * se_pl, pred + r["t_crit_placebo"] * se_pl

c1, c2, c3 = st.columns(3)
c1.metric("Change in taxed-beverage volume (metro)", f"{pct(pred):+.1%}")
c2.metric("95% interval (clustered)", f"{pct(lo):+.1%} to {pct(hi):+.1%}")
c3.metric("95% interval (placebo-based)", f"{pct(plo):+.1%} to {pct(phi):+.1%}")

st.markdown(f"At **{rate:g} cents per ounce**, if **{bias:.0%}** of the estimate is hidden bias, a fall of "
            f"{target}% or more is **{'reached' if pred <= thr else 'not reached'}** by the point estimate, and is "
            f"{'inside' if lo <= thr <= hi else 'outside'} the clustered interval. Zero is "
            f"{'inside' if lo <= 0 <= hi else 'outside'} it.")

if city_share < 1:
    pred_c, se_c = pred / city_share, se / city_share
    st.info(f"**Inside city limits (illustrative).** If the city is {city_share:.0%} of metro volume and suburban "
            f"purchases did not change, the city-level change is about **{pct(pred_c):+.1%}** (95% CI "
            f"{pct(pred_c - r['t_crit_cluster'] * se_c):+.1%} to {pct(pred_c + r['t_crit_cluster'] * se_c):+.1%}). "
            f"The share is your assumption, not something the data measure, and cross-border shopping would push "
            f"the true city effect further from zero than this.")

if rate != RATE0:
    st.warning(f"**Extrapolation.** The data contain one tax rate, {RATE0:g} cents per ounce, in one metro. This "
               f"scenario scales the estimate by {k:.2f}x, assuming the effect is exactly proportional to the rate. "
               f"The data cannot test that assumption.")

st.caption(
    f"Intervals are estimate ± t × SE (clustered SE {r['se']:.3f}; placebo-based SE {r['se_placebo']:.3f}, "
    "the wider one, because only one metro was treated). They reflect sampling noise in the design, not hidden "
    f"bias, which is what the bias slider is for. A hidden confounder explaining {r['robustness_value']:.1%} of the "
    "remaining variance in both treatment and outcome would bring the estimate to zero."
)

# --- A figure that moves with the inputs -------------------------
grid = np.linspace(-1.0, 1.0, 81)
preds = r["estimate"] * (1 - grid) * k

fig, ax = plt.subplots(figsize=(7, 4))
ax.fill_between(grid, pct(preds - r["t_crit_placebo"] * se_pl), pct(preds + r["t_crit_placebo"] * se_pl),
                alpha=0.1, color="tab:blue", label="95% placebo-based interval")
ax.fill_between(grid, pct(preds - r["t_crit_cluster"] * se), pct(preds + r["t_crit_cluster"] * se),
                alpha=0.25, color="tab:blue", label="95% CI (clustered)")
ax.plot(grid, pct(preds), color="tab:blue", label="Change in volume")
ax.axvline(bias, ls="--", color="red")
ax.axhline(0, ls=":", color="grey")
ax.axhline(pct(thr), ls="--", color="darkorange", label=f"{target}% fall (your target)")
ax.yaxis.set_major_formatter(PercentFormatter(1.0))
ax.set_xlabel("Assumed hidden bias (share of the estimate)")
ax.set_ylabel("Change in taxed-beverage volume (metro)")
ax.legend(fontsize=8)
st.pyplot(fig)
