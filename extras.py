"""Robustness, CFO scenarios, day-halo (bonus) and 4-week forecast (bonus). Writes docs/extras.md."""
import numpy as np, pandas as pd
f = pd.read_parquet("data/fact.parquet")
a = pd.read_csv("data/experiment_assignment.csv").merge(pd.read_csv("data/customers.csv"), on="customer_id").set_index("customer_id")
start = pd.Timestamp("2026-09-28")
f["cm_var"] = f.net_revenue - f.rider_cost - f.packaging_cost
post, pre = f[f.since_launch], f[~f.since_launch]
night = post[post.daypart=="Night"]
cnt = lambda d: d.groupby("customer_id").size().reindex(a.index, fill_value=0).astype(float)

# regression adjustment (HC1) for pre-launch orders and signup date
y = cnt(night).values
x1 = cnt(pre).values; x2 = pd.to_datetime(a.signup_date).map(pd.Timestamp.toordinal).values
X = np.column_stack([np.ones(len(a)), (a.experiment_group=="free_delivery").astype(float), x1-x1.mean(), x2-x2.mean()])
b = np.linalg.lstsq(X,y,rcond=None)[0]; e = y-X@b; inv = np.linalg.inv(X.T@X)
se = np.sqrt((inv@(X.T*(e**2))@X@inv)[1,1]*len(y)/(len(y)-4))
adj = f"Adjusted difference in night orders per user: {b[1]:.4f} (95% CI {b[1]-1.96*se:.4f} to {b[1]+1.96*se:.4f})."

# scenarios: rupees per week, based on the last 4 weeks
last = night[night.ts_ist >= start + pd.Timedelta(weeks=4)]
users = a.city.value_counts(); gu = a.groupby(["city","experiment_group"]).size()
rows=[]
for c in users.index:
    l = last[last.city==c]; ctl = l[l.experiment_group=="control"]
    act = l.cm_var.sum()/4 - 4*7*2300
    orders_fee = len(ctl)/4/gu[(c,"control")]*users[c]
    pm = ctl.cm_var.mean()
    rows.append(dict(city=c, current_pnl_wk=act, fee_all_orders_per_store_night=orders_fee/28,
        fee_all_pnl_wk=orders_fee*pm-4*7*2300, breakeven_orders_per_store_night=2300/pm,
        fee_all_2_stores_full_retention_pnl_wk=orders_fee*pm-2*7*2300))
sc = pd.DataFrame(rows).set_index("city"); sc.loc["TOTAL"]=sc.sum()
sc.loc["TOTAL",["fee_all_orders_per_store_night","breakeven_orders_per_store_night"]]=np.nan

# halo: difference in differences on day orders, night adopters vs non-adopters
adopt = pd.Series(np.where(cnt(night)>0,"night adopter","non-adopter"), index=a.index)
day = f[f.daypart=="Day"]
h = pd.DataFrame({"pre_day_per_week":cnt(day[~day.since_launch])/8, "post_day_per_week":cnt(day[day.since_launch])/8, "g":adopt}).groupby("g").mean()
h["change"]=h.post_day_per_week-h.pre_day_per_week

# forecast: city x weekday mean of last 4 weeks; backtest on the previous fold
daily = f[f.daypart=="Night"].assign(d=lambda x:x.ts_ist.dt.normalize()).groupby(["city","d"]).size().unstack(0).fillna(0)
def fc(train, days):
    m = train.tail(28).groupby(train.tail(28).index.dayofweek).mean()
    return pd.DataFrame(m.loc[days.dayofweek].values, index=days, columns=train.columns)
tr, te = daily.iloc[:-14], daily.iloc[-14:]
p = fc(tr, te.index)
wape = (p-te).abs().values.sum()/te.values.sum()
bias = p.values.sum()/te.values.sum()-1
fut = pd.date_range(daily.index.max()+pd.Timedelta(days=1), periods=28)
fd = fc(daily, fut); fw = fd.groupby((np.arange(28)//7)+1).sum().round().astype(int); fw.index.name="forecast week"
fd.to_csv("data/forecast.csv", index_label="date")

md=f"""# Robustness, scenarios and bonus analyses

## Regression adjustment
{adj}

## Night P&L scenarios (₹ per week, last 4 weeks)
The fee-for-all columns scale the control group's demand to all assigned users. The 2-store column is hypothetical: it assumes no night demand is lost when two stores per city close.

{sc.round(1).to_markdown()}

## Do night users order more by day? (day orders per user per week)
{h.round(4).to_markdown()}

Adopters chose themselves, so this is correlation, not proof of a causal halo.

## 4-week night demand forecast (orders)
From {fut[0].date()}. Method: city x weekday average of the last 28 days. 14-day holdout: WAPE {wape:.1%}, bias {bias:+.1%}.

{fw.to_markdown()}
"""
open("docs/extras.md","w").write(md); print(md)
