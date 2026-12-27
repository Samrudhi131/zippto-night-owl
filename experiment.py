"""Experiment readout: user-level (the randomisation unit) intention-to-treat analysis.
Run after run_analysis.py. Writes docs/experiment.md."""
import numpy as np, pandas as pd
from scipy import stats

f = pd.read_parquet("data/fact.parquet")
a = pd.read_csv("data/experiment_assignment.csv").merge(pd.read_csv("data/customers.csv"), on="customer_id")
T, C = "free_delivery", "control"
grp = a.set_index("customer_id").experiment_group
post, pre = f[f.since_launch], f[~f.since_launch]
night = post[post.daypart == "Night"]
f["cm_var"] = f.net_revenue - f.rider_cost - f.packaging_cost
post, night = f[f.since_launch], f[f.since_launch & (f.daypart == "Night")]

def per_user(d, col=None):
    g = d.groupby("customer_id")
    s = g.size() if col is None else g[col].sum()
    return s.reindex(grp.index, fill_value=0).astype(float)

def welch(x):
    t, c = x[grp == T], x[grp == C]
    diff = t.mean() - c.mean()
    se = np.sqrt(t.var()/len(t) + c.var()/len(c))
    return dict(treatment=t.mean(), control=c.mean(), diff=diff, lo=diff-1.96*se, hi=diff+1.96*se,
                lift_pct=100*diff/c.mean(), p=stats.ttest_ind(t, c, equal_var=False).pvalue)

def ratio(d, col):
    """Per-order mean with users as clusters (delta method)."""
    g = d.groupby("customer_id")[col].agg(["sum", "count"]).join(grp)
    res = {}
    for k, x in g.groupby("experiment_group"):
        r = x["sum"].sum()/x["count"].sum()
        e = x["sum"] - r*x["count"]
        res[k] = (r, e.var()/len(x)/x["count"].mean()**2)
    diff = res[T][0]-res[C][0]; se = np.sqrt(res[T][1]+res[C][1])
    return dict(treatment=res[T][0], control=res[C][0], diff=diff, lo=diff-1.96*se, hi=diff+1.96*se,
                lift_pct=100*diff/abs(res[C][0]), p=2*stats.norm.sf(abs(diff/se)))

# --- randomisation checks
n = grp.value_counts()
srm_p = stats.chisquare([n[T], n[C]]).pvalue
city_p = stats.chi2_contingency(pd.crosstab(a.experiment_group, a.city))[1]
a["signup_ord"] = pd.to_datetime(a.signup_date).map(pd.Timestamp.toordinal)
bal = {
    "signup date (ordinal day)": welch(a.set_index("customer_id").signup_ord.reindex(grp.index)),
    "pre-launch orders per user": welch(per_user(pre)),
    "pre-launch GMV per user": welch(per_user(pre, "gmv")),
}

# --- effects
effects = {
    "Night conversion (share with 1+ night order)": welch((per_user(night) > 0).astype(float)),
    "Night orders per assigned user": welch(per_user(night)),
    "Night orders per night user (not randomised comparison)": None,
    "Night AOV (₹)": ratio(night, "gmv"),
    "Variable margin per night order (₹)": ratio(night, "cm_var"),
    "Night variable margin per assigned user (₹)": welch(per_user(night, "cm_var")),
    "Day orders per assigned user": welch(per_user(post[post.daypart == "Day"])),
    "Total orders per assigned user": welch(per_user(post)),
    "Total variable margin per assigned user (₹)": welch(per_user(post, "cm_var")),
}
conv = per_user(night)
nu = conv[conv > 0]
t_, c_ = nu[grp.loc[nu.index] == T], nu[grp.loc[nu.index] == C]
se = np.sqrt(t_.var()/len(t_)+c_.var()/len(c_)); d = t_.mean()-c_.mean()
effects["Night orders per night user (not randomised comparison)"] = dict(
    treatment=t_.mean(), control=c_.mean(), diff=d, lo=d-1.96*se, hi=d+1.96*se,
    lift_pct=100*d/c_.mean(), p=stats.ttest_ind(t_, c_, equal_var=False).pvalue)

# --- novelty: weekly lift with CI, and a slope test
start = pd.Timestamp("2026-09-28")
rows = []
for w in range(8):
    d_ = night[((night.ts_ist - start).dt.days // 7) == w]
    r = welch(per_user(d_))
    rel = 100/r["control"]
    rows.append(dict(week=w+1, treatment=r["treatment"], control=r["control"],
                     lift_pct=r["lift_pct"], lo=r["lo"]*rel, hi=r["hi"]*rel))
wk = pd.DataFrame(rows)
# per-user slope of weekly night orders (keeps within-user correlation)
m = night.assign(w=((night.ts_ist - start).dt.days // 7)).groupby(["customer_id", "w"]).size().unstack(fill_value=0)
m = m.reindex(index=grp.index, columns=range(8), fill_value=0)
x = np.arange(8) - 3.5
slope = pd.Series(m.values @ x / (x @ x), index=grp.index)
trend = welch(slope)

def table(d):
    out = pd.DataFrame(d).T[["treatment","control","diff","lo","hi","lift_pct","p"]]
    out.columns = ["free delivery","control","difference","95% CI low","95% CI high","lift %","p"]
    return out.apply(lambda s: s.map(lambda v: f"{v:.4g}")).to_markdown(disable_numparse=True)

md = f"""# Experiment readout: free night delivery vs control

## Randomisation
- Assigned: {n[T]:,} free delivery, {n[C]:,} control. Sample-ratio test p = {srm_p:.3f}.
- City mix chi-square p = {city_p:.3f}.

{table(bal)}

## Effects since launch (intention to treat)
{table(effects)}

## Novelty check: weekly lift in night orders per assigned user
{wk.round(4).to_markdown(index=False)}

Difference in per-user weekly slope (free - control): {trend['diff']:.5f}
(95% CI {trend['lo']:.5f} to {trend['hi']:.5f}, p = {trend['p']:.3f}).
"""
open("docs/experiment.md","w").write(md)
wk.to_csv("data/weekly_lift.csv", index=False)
print(md)
