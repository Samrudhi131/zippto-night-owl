"""Builds docs/cfo_memo.pdf (1 page) and docs/report.pdf."""
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, Spacer, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

D="/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("S",D+"DejaVuSans.ttf")); pdfmetrics.registerFont(TTFont("B",D+"DejaVuSans-Bold.ttf"))
pdfmetrics.registerFontFamily("S",normal="S",bold="B",italic="S",boldItalic="B")
ss=getSampleStyleSheet()
for n in ("Normal","Bullet"): ss[n].fontName="S"; ss[n].fontSize=8.8; ss[n].leading=12; ss[n].spaceAfter=4
ss["Title"].fontName="B"; ss["Title"].fontSize=14
ss["Heading2"].fontName="B"; ss["Heading2"].fontSize=10.5
P=lambda t,s="Normal":Paragraph(t,ss[s]); H=lambda t:P(t,"Heading2")
B=lambda xs:[Paragraph(x,ss["Bullet"],bulletText="•") for x in xs]
def T(rows,w=None):
    cell=[[Paragraph(f"<b>{c}</b>" if i==0 else str(c),ss["Normal"]) for c in r] for i,r in enumerate(rows)]
    return Table(cell,colWidths=w,style=[("GRID",(0,0),(-1,-1),.4,colors.lightgrey),("BACKGROUND",(0,0),(-1,0),colors.whitesmoke),("VALIGN",(0,0),(-1,-1),"TOP")])
def doc(name,story): SimpleDocTemplate(name,pagesize=A4,leftMargin=44,rightMargin=44,topMargin=36,bottomMargin=36).build(story)

f=pd.read_parquet("data/fact.parquet"); p=f[f.since_launch].copy()
p["cm"]=p.net_revenue-p.rider_cost-p.packaging_cost
night=p.daypart=="Night"
p["store"]=0.0; p.loc[night,"store"]=2300*896/night.sum()
p["cm_full"]=p.cm-p.store

memo=[P("CFO memo: Night Owl (00:00–04:00)","Title"),
 P("Data: 28 Sep to 22 Nov 2026, cleaned delivered orders."),
 H("Decision"),
 P("<b>Do not keep nights in their current form. End free delivery now. Stop night service in Gurugram and Hyderabad. Keep Bengaluru and Mumbai at a ₹25 fee for an 8-week test with a stop rule.</b>"),
 H("Evidence"),
 *B(["<b>Nights lose money.</b> ₹-21.52 per night order against ₹+97.17 by day, about ₹82k a week in the last 4 weeks. Orders cover rider and packaging (+₹49) but not the ₹2,300 per store-night.",
     "<b>The habit did not last.</b> Free delivery lifted night orders 14.85% overall, but the weekly lift fell from +37% (week 1) to 0% (week 8). It had no significant effect on how many users tried nights, or on day orders, and it cost ₹7 of margin per assigned user.",
     "<b>The loss is concentrated in two cities.</b> Gurugram and Hyderabad lose about ₹51–52 per night order at roughly 23 orders per store-night. At a ₹25 fee they would need 36–38 and reach about 21–22. Bengaluru (43) and Mumbai (37) reach break-even."]),
 H("Expected effect (estimate, from the control group, last 4 weeks)"),
 T([["Option","Night P&L per week"],["Today","−₹81.6k"],["₹25 fee everywhere, same stores","−₹43.2k"],["Recommended: Bengaluru + Mumbai at ₹25, others closed","+₹10.4k"],["Close all nights","₹0 (gives up ₹48.7 per order before store cost)"]],[300,200]),
 H("Stop rule for Bengaluru and Mumbai"),
 P("After 8 weeks, keep a city only if it averages at least 38 orders per store-night (Bengaluru) or 36 (Mumbai) <i>and</i> contribution after refunds is positive. On current numbers neither would pass the refund condition, so refunds must fall or orders must grow. Otherwise close it or trial two stores."),
 H("Risks"),
 *B(["<b>The margin is thin.</b> The cost sheet ignores refunds. Deducting refunded GMV (about ₹13 per night order) puts even Bengaluru and Mumbai below break-even.",
     "Users who had free delivery may order less than control once a fee returns.",
     "The ₹2,300 store cost is assumed avoidable. Leases or staff contracts may not be.",
     "Eight weeks is short, with no festival or seasonal comparison. Customers in closed cities may churn by day.",
     "Upside not in the base case: two stores instead of four per city could turn all cities positive, but only if demand and delivery times hold. Untested."])]
doc("docs/cfo_memo.pdf",memo)

bands=pd.cut(p.hr,[-1,3,11,16,21,23],labels=["Night 00-04","Morning","Afternoon","Evening","Late"])
piv=p.pivot_table(index=bands,columns="city",values="cm_full",observed=True)
def mtab(df,first): return T([[first,*df.columns]]+[[i,*[f"{v:,.1f}" for v in r]] for i,r in zip(df.index,df.values)])
wf=p.groupby("daypart")[["gmv","discount","delivery_fee","net_revenue","rider_cost","packaging_cost","store","cm_full","refunded"]].mean()
wf.loc[:,"after refunds"]=wf.cm_full-wf.refunded
wf=wf.T

def md_table(path,heading):
    lines=open(path).read().split(heading)[1].strip().split("\n")
    rows=[]
    for l in lines:
        if not l.startswith("|"): 
            if rows: break
            continue
        if set(l)<=set("|:- "): continue
        rows.append([c.strip() for c in l.strip("|").split("|")])
    return T(rows)
wk=pd.read_csv("data/weekly_lift.csv")

story=[P("Zippto Night Owl: analysis report","Title"),
 H("M1. Data quality"),
 P("Raw 340,249 rows → 336,547 after de-duplication → 335,647 after removing test orders → <b>316,981 delivered orders</b> (also 10,005 refund and 8,661 cancelled rows)."),
 T([["Issue","Rows","Fix"],
  ["Duplicate (order_id, status). 1,133 are exact copies; 2,569 are the same order from app (IST) and legacy_pos (UTC)","3,702 removed","Convert time and city first, then keep one. All pairs then match"],
  ["legacy_pos timestamps in UTC (Z suffix)","102,224 raw","Add 5h30m. Without this, 17,710 rows get the wrong night/day flag"],
  ["City variants (Bombay, Bangalore, BLR, Gurgaon, Hyd, case, spaces)","102,359 raw","Map to 4 cities; agrees with store and rider city"],
  ["Test orders (is_test, C_TEST_QA, ₹1)","917 raw; 900 after de-dup","Removed"],
  ["Refunds as negative rows (ID ends -R)","10,128 raw; 10,005 clean","Summed onto the parent order. All match a delivered order"],
  ["Cancelled orders","8,661 clean","Excluded"]],[235,85,187]),
 H("M2. Unit economics since launch (₹ per delivered order)"),
 P("Net revenue = 22% × (GMV − discount) + delivery fee. Rider cost is by hour. Packaging is ₹7. Store cost is 16 stores × 56 nights × ₹2,300, spread over night orders (no store-night was empty)."),
 mtab(wf,"Line"),
 P("The contribution line follows the cost sheet and excludes refunds. “After refunds” is a stricter view that deducts all refunded GMV."),
 P("<b>Contribution per order by hour band and city</b>"), mtab(piv,"Hour band"),
 P("<b>Night orders are not margin-positive in any city.</b> No orders are recorded from 04:00 to 06:00."),
 H("M3. The 12 questions"), P("Queries are in docs/answers.md and sql/02_questions.sql."),
 T([["#","Answer"],["1","316,981"],["2","Bengaluru ₹32,123,771.74; Mumbai ₹29,164,027.49; Gurugram ₹17,017,372.66; Hyderabad ₹16,815,852.52"],["3","16.89%"],["4","Night ₹475.08; day ₹575.30"],["5","Night 80.31%; day 66.58%"],["6","Night ₹-21.52; day ₹97.17"],["7","Hyderabad (₹-52.14)"],["8","85.72% of 8,968 night customers"],["9","Night 2.719%; day 1.810%"],["10","3,702"],["11","102,224"],["12","Free 0.7467; control 0.6501; lift 14.85%"]],[30,477]),
 PageBreak(),
 H("M4. Experiment readout"),
 P("Unit: assigned customer, intention to treat (21,098 free delivery; 20,902 control). Sample-ratio p = 0.339, city mix p = 0.492, pre-launch orders p = 0.83. Signup date differs by 3 days (p = 0.009); adjusting for it and pre-launch orders leaves the night-order effect unchanged (+0.097, 95% CI 0.067 to 0.127)."),
 md_table("docs/experiment.md","## Effects since launch (intention to treat)"),
 P("AOV and margin per order are conditional on ordering, so treat them as descriptive. Their intervals cluster by user."),
 P("<b>Novelty: weekly lift in night orders per assigned user</b>"),
 T([["Week","Lift %","95% CI"]]+[[int(r.week),f"{r.lift_pct:.1f}",f"{r.lo:.1f} to {r.hi:.1f}"] for r in wk.itertuples()],[60,80,160]),
 P("The per-user weekly trend differs between groups (p &lt; 0.001). <b>The 8-week average overstates the lasting effect.</b> Could the result be wrong? The early lift is solid. The long-run value is uncertain: 8 weeks, one launch period, and possible spillover within households or through shared store capacity."),
 H("Bonus: day ordering and forecast"),
 P("Day orders per user per week: night adopters 0.432 → 0.430; non-adopters 0.425 → 0.430. No sign that adopters order more by day. Adopters are self-selected, so this is not causal."),
 md_table("docs/extras.md","## 4-week night demand forecast (orders)"),
 P("Weekday averages of the last 28 days, so the four weeks are identical by design. 14-day holdout WAPE 7.9%, bias +2.2%. It assumes the current fee split and stores continue."),
 H("M7. AI judgment"),
 *B(["<b>Where AI helped:</b> Claude (Anthropic) profiled the data and drafted the SQL, experiment code, dashboard, forecast, report and memo.",
     "<b>How it was checked:</b> all 12 answers were recomputed in separate pandas code (verify.py) from the raw file and matched the SQL. Duplicate pairs were compared column by column after time and city normalisation. Refunds were matched to parent orders.",
     "<b>Where it was wrong:</b> the first SQL wrote constants such as 7.0 without a type. DuckDB read them as DECIMAL, and the experiment script crashed subtracting them from floats. Fixed with explicit ::DOUBLE casts."])]
doc("docs/report.pdf",story)

# The submission asks for the memo inside the report: put it first
from pypdf import PdfWriter
w=PdfWriter()
w.append("docs/cfo_memo.pdf"); w.append("docs/report.pdf")
w.write("docs/report.pdf")
