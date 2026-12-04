"""Count (M1) and share (M2) charts for employer rankings. Excludes the 'Other' rollup row from bars, notes it in caption."""
import csv, json, os, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")
rows=[r for r in csv.DictReader(open(f"{D}/analysis/employer_rankings.csv")) if r["employer_key"]!="_other"][:20]
cov=json.load(open(f"{D}/analysis/employer_coverage.json"))
os.makedirs(f"{D}/charts",exist_ok=True)
names=[r["employer"] for r in rows][::-1]
cap=(f"Self-reported, unverified signer records (public list, {cov['mode']} scrape; n={cov['total_public_records']:,}). "
     f"Not verified or unique employees. NVIDIA includes {cov['current_employment_via_campaign_label_only']:,} records with no employer in title, "
     f"attributed via the campaign's 'current employee' label.")
def bar(vals,fname,title,xlabel,fmt):
    fig,ax=plt.subplots(figsize=(9,7))
    col=["#76b900" if n=="NVIDIA" else "#555" for n in names]
    ax.barh(names,vals,color=col)
    for i,v in enumerate(vals): ax.text(v,i,"  "+fmt(v),va="center",fontsize=8)
    ax.set_title(title,loc="left",fontsize=12,weight="bold"); ax.set_xlabel(xlabel)
    for s in ("top","right"): ax.spines[s].set_visible(False)
    fig.text(0.01,0.01,cap,fontsize=6.5,wrap=True,ha="left")
    fig.tight_layout(rect=(0,0.05,1,1))
    for ext in ("svg","png"): fig.savefig(f"{D}/charts/{fname}.{ext}",dpi=150)
    plt.close(fig)
bar([int(r["m1_current_signer_records"]) for r in rows][::-1],"employers_count","Top employers named by Stand with Jensen signers (count)",
    "M1: publicly listed signer records classified as current employment",lambda v:f"{v:,}")
bar([float(r["m2_share_of_current_employment_records"])*100 for r in rows][::-1],"employers_share","Top employers: share of current-employment signer records",
    f"M2: % of {cov['m2_denominator_current_employment_with_employer']:,} records with a parsed current employer",lambda v:f"{v:.1f}%")
print("charts ok")
