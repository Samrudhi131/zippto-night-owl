"""Independent pandas recomputation of the 12 answers (no shared SQL)."""
import pandas as pd, numpy as np
o = pd.read_csv("data/orders.csv.gz"); u = o.created_at.str.endswith("Z")
o["t"] = pd.to_datetime(o.created_at.str.replace("T"," ").str.rstrip("Z")) + pd.to_timedelta(np.where(u,330,0),unit="m")
k = o.drop_duplicates(["order_id","status"]); dups = len(o)-len(k); k = k[~k.is_test].copy()
k["city"] = k.city.str.strip().str.lower().replace({"bombay":"mumbai","bangalore":"bengaluru","blr":"bengaluru","gurgaon":"gurugram","hyd":"hyderabad"}).str.title()
ref = -k[k.status=="REFUNDED"].set_index(k[k.status=="REFUNDED"].order_id.str[:-2]).gmv
d = k[k.status=="DELIVERED"].copy(); d["ref"] = d.order_id.map(ref).fillna(0)
p = d[d.t>="2026-09-28"].copy(); p["n"] = p.t.dt.hour<4
rider = pd.read_csv("data/cost_rider_by_hour.csv").set_index("hour").rider_cost_per_order
p["cm"] = .22*(p.gmv-p.discount)+p.delivery_fee-p.t.dt.hour.map(rider)-7
store = 2300*16*56
print("Q1",len(d)); print("Q2",(p.gmv-p.ref).groupby(p.city).sum().round(2).sort_values(ascending=False).to_dict())
print("Q3",round(100*p.n.mean(),2)); g=p.groupby("n")
print("Q4",g.gmv.mean().round(2).to_dict()); print("Q5",(100*(p.delivered_minutes<=p.promised_minutes).groupby(p.n).mean()).round(2).to_dict())
print("Q6",((g.cm.sum()-pd.Series({False:0,True:store}))/g.size()).round(2).to_dict())
x=p[p.n].groupby("city").cm; print("Q7",((x.sum()-store/4)/x.size()).round(2).to_dict())
c=p[p.n].customer_id.value_counts(); print("Q8",round(100*(c>=2).mean(),2))
print("Q9",(100*g.ref.sum()/g.gmv.sum()).round(3).to_dict()); print("Q10",dups,"Q11",u.sum())
a=pd.read_csv("data/experiment_assignment.csv"); per=c.reindex(a.customer_id,fill_value=0).groupby(a.experiment_group.values).mean(); print("Q12",per.round(4).to_dict(), round(100*(per.free_delivery/per.control-1),2))
# data-quality facts for the report
naive = pd.to_datetime(o.created_at.str.replace("T"," ").str.rstrip("Z"))
print("night flag flips without tz fix", ((naive.dt.hour<4)!=(o.t.dt.hour<4)).sum())
print("same-system exact copies", o.duplicated().sum())
