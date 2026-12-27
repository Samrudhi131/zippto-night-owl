import pandas as pd, plotly.express as px, streamlit as st
st.set_page_config(page_title="Zippto Night Owl", layout="wide")
BANDS = ["Night 00-04","Morning 06-12","Afternoon 12-17","Evening 17-22","Late 22-24"]

@st.cache_data
def load():
    f = pd.read_parquet("data/fact.parquet")
    f["band"] = pd.cut(f.hr,[-1,3,11,16,21,23],labels=BANDS).astype(str)
    f["week"] = pd.to_datetime(f.week).dt.date
    f["grp"] = f.experiment_group.fillna("unassigned")
    night = (f.daypart=="Night") & f.since_launch
    key = [f.store_id, f.ts_ist.dt.date]
    f["store_cost"] = 0.0
    f.loc[night,"store_cost"] = 2300/f[night].groupby([k[night] for k in key]).order_id.transform("size")
    f["margin"] = f.net_revenue - f.rider_cost - f.packaging_cost - f.store_cost
    return f

f = load()
st.title("Zippto Night Owl")
st.caption("Delivered, de-duplicated, IST. Night store cost is split across each store-night's orders, so it follows your filters.")
s = st.sidebar
def pick(label, col, opts):
    v = s.multiselect(label, opts)
    return f[col].isin(v) if v else pd.Series(True, index=f.index)
m = (pick("City","city",sorted(f.city.unique())) & pick("Hour band","band",BANDS)
     & pick("Week (Monday)","week",sorted(f.week.unique())) & pick("Experiment group","grp",["free_delivery","control"]))
if s.checkbox("Since launch only", True): m &= f.since_launch
d = f[m]
if d.empty: st.warning("No orders match these filters."); st.stop()

def kpis(g):
    c = g.customer_id.value_counts()
    return {"Orders":len(g),"GMV (₹)":g.gmv.sum(),"AOV (₹)":g.gmv.mean(),"Margin/order (₹)":g.margin.mean(),
            "Repeat rate %":100*(c>=2).mean(),"On-time %":100*g.on_time.mean()}
for col,(k,v) in zip(st.columns(6), kpis(d).items()):
    col.metric(k, f"{v:,.0f}" if k in ("Orders","GMV (₹)") else f"{v:,.1f}")

metric = st.selectbox("Trend metric", list(kpis(d)))
w = pd.DataFrame([{"week":k[0],"daypart":k[1],**kpis(g)} for k,g in d.groupby(["week","daypart"])])
st.plotly_chart(px.line(w,x="week",y=metric,color="daypart",markers=True), width="stretch")

st.subheader("Drill-down: city → store → orders")
def tab(col): return pd.DataFrame({k:kpis(g) for k,g in d.groupby(col)}).T.round(1)
st.dataframe(tab("city"), width="stretch")
city = st.selectbox("City", sorted(d.city.unique()))
d_city = d[d.city==city]
st.dataframe(pd.DataFrame({k:kpis(g) for k,g in d_city.groupby("store_id")}).T.round(1), width="stretch")
store = st.selectbox("Store", sorted(d_city.store_id.unique()))
st.dataframe(d_city[d_city.store_id==store][["order_id","ts_ist","grp","gmv","discount","delivery_fee","margin","on_time"]].sort_values("ts_ist",ascending=False).head(500), width="stretch", hide_index=True)

st.subheader("Experiment: weekly night-order lift from free delivery")
wl = pd.read_csv("data/weekly_lift.csv")
st.plotly_chart(px.line(wl,x="week",y="lift_pct",markers=True,error_y=wl.hi-wl.lift_pct,error_y_minus=wl.lift_pct-wl.lo,labels={"lift_pct":"lift %"}), width="stretch")
st.caption("Per assigned user, all cities, 95% CI. Not affected by the filters.")
