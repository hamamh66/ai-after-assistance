"""What remains after AI assistance? Script version of Code/AI_After_Assistance.ipynb.
H. Hamam. Run from the repository root or from Code/:  python3 Code/after_assistance.py
Generated from the notebook; edit the notebook, not this file."""

# # What remains after AI assistance?
# **H. Hamam • Université de Moncton • v1.0.0**
# 
# Reproducible analysis for the article *What remains after AI assistance? Sharp bounds on uncertainty in tutor and advice comparisons*. Every figure, table and number in the article is regenerated from transcribed published aggregates in `Data/`; no participant-level records are used.
# 
# | Section | Content |
# |---|---|
# | 0 | Setup, inputs and interval rules |
# | 1 | Study timeline (Fig. 1) |
# | 2 | Evidence audit (Fig. 2) |
# | 3–5 | Tutor comparison, dependence, weighted objective (Figs. 3–5) |
# | 6 | Conditional decision accuracy of advice cues (Fig. 6) |
# | 7 | Optional participant-level reanalysis (skipped by default) |
# | 8 | Social outcomes (Fig. 7) |
# | 9 | Export of aggregate analyses |
# | 10 | Sharp variance bounds from two response totals (Table 4, Fig. 8) |
# | 11 | Manuscript consistency checks and Drive backup |
# 
# **Running.** Run all cells in order (about 10 s on a CPU). In Google Colab, work files go to `/content/AI_After_Assistance_run` and the small result files (figures, tables, JSON and CSV) are copied to `MyDrive/Outputs/AI_After_Assistance/` at the end. Elsewhere, outputs stay in `./AI_After_Assistance_run`. Every step prints its progress. Section 11 stops with an error if any reproduced number differs from the value printed in the article.

import os, sys, io, json, math, time, shutil, itertools
from pathlib import Path

T0 = time.time()
def step(msg):
    print(f"[{time.time()-T0:6.1f} s] {msg}", flush=True)

step("Checking environment")
IN_COLAB = "google.colab" in sys.modules
PROJECT = "AI_After_Assistance"
if IN_COLAB:
    import subprocess
    from importlib.util import find_spec as _fs
    if _fs("reportlab") is None:
        step("Installing reportlab (used for two vector figures)")
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "reportlab>=4,<5"], check=True)
    from google.colab import drive
    step("Colab detected: mounting Google Drive (read inputs, back up small results)")
    drive.mount("/content/drive")
    WORK = Path("/content") / (PROJECT + "_run")
    DRIVE_OUT = Path("/content/drive/MyDrive/Outputs") / PROJECT
    DATASETS = Path("/content/drive/MyDrive/Datasets")
else:
    WORK = Path.cwd() / (PROJECT + "_run")
    DRIVE_OUT = None
    DATASETS = Path.cwd() / "Datasets"
FIG = WORK / "Figures"
TAB = WORK / "Tables"
DAT = WORK / "Data"
for p in (FIG, TAB, DAT):
    p.mkdir(parents=True, exist_ok=True)
step(f"Working folder: {WORK}")
step(f"Drive output folder: {DRIVE_OUT if DRIVE_OUT else 'not used (not in Colab)'}")
import numpy as np
from importlib.util import find_spec
PLOTS=find_spec('matplotlib') is not None and os.getenv('AFTER_PLOTS','1')!='0'
if not PLOTS: print('Matplotlib plots disabled. All numerical analyses remain active.')
if PLOTS:
    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, Rectangle, Polygon
    from matplotlib.lines import Line2D
    step(f"numpy {np.__version__}, matplotlib {matplotlib.__version__}")

    INK, TEAL, RED, GRAY, PALE, GOLD, BLUE = ("#142F47", "#00776E", "#AE4427",
                                             "#536779", "#EAF1F4", "#916207", "#2F5F98")
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 8.5, "axes.titlesize": 9,
        "axes.labelsize": 8.5, "xtick.labelsize": 8, "ytick.labelsize": 8,
        "legend.fontsize": 7.5, "axes.edgecolor": GRAY, "axes.labelcolor": INK,
        "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False,
        "axes.spines.right": False, "pdf.fonttype": 42, "svg.fonttype": "none",
        "figure.dpi": 110, "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
    })

    def save(fig, name):
        """Save a figure as vector PDF (for LaTeX) and PNG (for preview)."""
        fig.savefig(FIG / f"{name}.pdf", metadata={"Author": "H. Hamam", "Title": name,
                                                   "Creator": "", "Producer": ""})
        fig.savefig(FIG / f"{name}.png", dpi=200)
        step(f"Saved Figures/{name}.pdf and .png")
        plt.close(fig)

RESULTS = {}      # aggregate outputs
CHECKS = []       # (description, passed)
def check(desc, ok):
    CHECKS.append((desc, bool(ok)))
    print(("  PASS  " if ok else "  FAIL  ") + desc)
    assert ok, desc



# ## 0. Inputs and interval rules
# CSV files take precedence over the embedded snapshot. Estimates use percentage points.

# ---------------------------------------------------------------
# 0.2  Input snapshot (transcribed published aggregates)
# ---------------------------------------------------------------
# Sources (DOI):
#   math    Bastani et al. 2025, PNAS, 10.1073/pnas.2422633122, Table 1 (coefficients x 100)
#   advice  Xing et al. 2026, Sci. Rep., 10.1038/s41598-026-80733-5, Fig. 3 and abstract
#   social  Li et al. 2026, J. Exp. Soc. Psychol., 10.1016/j.jesp.2026.104911, Table 1
#   audit   original coding of nine reports (positive documentation flags only)
import csv

SNAPSHOT = {
"math.csv": """arm,practice,se_practice,exam,se_exam
GPT Base,13.7,3.1,-5.4,2.2
GPT Tutor,36.1,3.2,-0.4,1.3
""",
"advice.csv": """arm,correct_accept,incorrect_accept,participants,items_per_type
Control,82,45,200,12
Source,81,36,200,12
Warning,75,28,200,12
Both,78,21,200,12
""",
"social.csv": """contrast,b,low95,high95
Peer vs journal,-0.14,-0.24,-0.04
Peer vs chatbot,-0.13,-0.23,-0.03
Chatbot vs journal,-0.01,-0.13,0.10
""",
"audit.csv": """report,domain,design,during,same_session_unaided,delayed_outcome,verified_interval,locator,interpretation
Bastani et al.,Learning,Class RCT,1,1,0,0,10.1073/pnas.2422633122 Table 1 and Fig 1,Practice and exam within session
Fan et al.,Learning,Lab RCT,1,0,0,0,10.1111/bjet.13544 abstract,Essay revision and transfer differ in construct
Barcaui,Learning,RCT,0,0,1,0,10.1016/j.ssaho.2025.102287 abstract,45-day test. No interval restriction assumed
Xing et al.,Judgement,Cue RCT,1,0,0,0,10.1038/s41598-026-80733-5 Fig 3,Fixed AI-style answers. Boundary case
De Freitas et al.,Social,Multi-study,1,0,1,0,10.1093/jcr/ucaf040 abstract,Repeated momentary relief across a week
Li et al.,Social,Peer trial,1,0,1,0,10.1016/j.jesp.2026.104911 Table 1 and section 2.2.1,Two-week loneliness comparison. Assigned texting is exposure
Guingrich and Graziano,Social,RCT,0,0,1,0,10.1609/aies.v8i2.36618 abstract,21-day assigned use. Perceived social impact
Folk and Dunn,Social,Panel,0,0,1,0,10.1177/09567976261427747 abstract,12-month observational panel
Zhang et al.,Social,Survey,0,0,0,0,10.1038/s41562-026-02516-2 abstract,Cross-sectional context only
""",
}

# If the notebook sits inside the Overleaf project (Code/), prefer the packaged CSVs.
candidates = [Path.cwd() / "Data", Path.cwd().parent / "Data"]
pkg = next((c for c in candidates if (c / "math.csv").exists()), None)
for name, text in SNAPSHOT.items():
    src = pkg / name if pkg and (pkg / name).exists() else None
    if src is not None:
        text = src.read_text(encoding="utf8")
    (DAT / name).write_text(text, encoding="utf8")
step(f"Inputs written to {DAT} (source: {'Overleaf Data/ folder' if pkg else 'embedded snapshot'})")

def read(name):
    with (DAT / f"{name}.csv").open(encoding="utf8") as f:
        return list(csv.DictReader(f))

MATH = {r["arm"]: {k: float(v) for k, v in r.items() if k != "arm"} for r in read("math")}
ADV = {r["arm"]: {k: float(v) for k, v in r.items() if k != "arm"} for r in read("advice")}
SOC = read("social")
AUD = read("audit")
step(f"Loaded {len(MATH)} tutor arms, {len(ADV)} cue arms, {len(SOC)} social contrasts, {len(AUD)} audited reports")

# ---------------------------------------------------------------
# 0.3  Statistical helpers
# ---------------------------------------------------------------
Z95, Z90 = 1.959964, 1.644854

def ci(est, se, z=Z95):
    return est - z * se, est + z * se

def classify(lo, hi, margin):
    """Decision label for an unaided-contrast interval [lo, hi] and margin delta>0."""
    if lo > margin:
        return "benefit"
    if hi < -margin:
        return "deficit"
    if -margin < lo and hi < margin:
        return "equivalent"
    return "uncertain"

def se_change(s_a, s_u, rho):
    """SE of G = D_u - D_a for a given sampling correlation rho (Eq. 3)."""
    return math.sqrt(s_u**2 + s_a**2 - 2 * rho * s_u * s_a)

check("classify: equivalence inside margin", classify(-1, 1, 2) == "equivalent")
check("classify: interval crossing margin is uncertain", classify(-2, 2, 2) == "uncertain")
check("classify: deficit below -margin", classify(-9, -1.5, 1) == "deficit")



# ## 1. Study timeline
# Separate access at assessment from access during the interval.

"""H. Hamam. Draw the five-phase design and reporting checklist."""
def framework(output):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.colors import HexColor
    c=Canvas(str(output),pagesize=(740,415),invariant=1)
    c.setAuthor('H. Hamam');c.setTitle('What remains after AI assistance?')
    ink,teal,red,ochre='#14314A','#006A62','#993D24','#855701'
    def box(x,y,w,h,bg):
        c.setFillColor(HexColor(bg));c.roundRect(x,y,w,h,5,fill=1,stroke=0)
    def label(x,y,s,sz=12,color=ink,bold=False):
        c.setFillColor(HexColor(color));c.setFont('Helvetica-Bold' if bold else 'Helvetica',sz)
        for j,part in enumerate(s.split('|')):c.drawCentredString(x,y-j*(sz+2),part)
    label(370,391,'What remains after AI assistance?',21,ink,True)
    for i,(t,d,col) in enumerate([('Baseline','before access',ink),('Assisted use','tool available',teal),('Removal','same session',red),('Interval','between tests',ink),('Follow-up','later assessment',ochre)]):
        x=114+i*125;box(x,321,120,52,col)
        label(x+60,351,t,14,'#FFFFFF',True);label(x+60,332,d,11,'#FFFFFF')
    for j,row in enumerate([['Learning','Prior score','Practice|with tutor','New items|without tutor','Other tools|used?','Retention|or transfer'],['Judgement','Initial answer','Advice accepted|or rejected','Independent|error detection','Other advice|available?','New uncued|decisions'],['Social|connection','Prior contact|and loneliness','Relief after|conversation','No direct|analogue','Continued|interaction?','Loneliness and|human contact']]):
        y=270-51*j
        box(2,y,108,46,'#DFEBF0')
        label(56,y+26 if j==2 else y+19,row[0],12,ink,True)
        for i,t in enumerate(row[1:]):
            box(114+i*125,y,120,46,'#F0F5F6')
            label(174+i*125,y+(26 if '|' in t else 19),t)
    label(370,140,'Record access during assessment separately from use between assessments.',14,ink,True)
    label(370,111,'Two decisions depend on the missing information',13,teal,True)
    label(370,91,'Does the tutor comparison survive a change of weights?   Can response totals establish a cue advantage?',13)
    for j,(letter,title) in enumerate(zip('AFTER',['Access|during testing','Follow-up time|and interval use','Target human|outcome','Estimand and|dependence','Reference|activity'])):
        x=2+j*148;box(x,4,143,65,teal)
        label(x+71,47,letter,18,'#FFFFFF',True);label(x+71,28,title,12,'#FFFFFF')
    c.save()

if find_spec('reportlab'):framework(FIG/'framework.pdf')


# ## 2. Evidence audit
# Unconfirmed features are left open. Reports are purposively selected.

step("Section 2: audit summary")
FLAGS = [("during", "Interaction-\nlinked"), ("same_session_unaided", "Same-session\nunaided"),
         ("delayed_outcome", "Multi-day\nobservation"), ("verified_interval", "Verified\nnon-use")]
counts = {k: sum(int(r[k]) for r in AUD) for k, _ in FLAGS}
both = sum(int(r["during"]) and int(r["delayed_outcome"]) for r in AUD)
no_judg = {k: sum(int(r[k]) for r in AUD if r["domain"] != "Judgement") for k, _ in FLAGS}
for k, lab in FLAGS:
    print(f"  {lab.replace(chr(10),' '):26s} {counts[k]} of {len(AUD)}")
print(f"  linked and multi-day in the same report: {both}")
RESULTS["audit"] = {"n_reports": len(AUD), "counts": counts, "linked_and_multiday": both,
                    "counts_without_judgement_example": no_judg}
check("audit counts match the article (5, 1, 5, 0; overlap 2)",
      [counts[k] for k, _ in FLAGS] == [5, 1, 5, 0] and both == 2)

if PLOTS:
    fig, ax = plt.subplots(figsize=(7.2, 3.35))
    ax.set_xlim(0, 100); ax.set_ylim(-1.6, len(AUD) + 1.5); ax.axis("off")
    cols = [56, 68.5, 81, 93.5]
    dom_col = {"Learning": TEAL, "Judgement": GOLD, "Social": BLUE}
    for x, (_, lab) in zip(cols, FLAGS):
        ax.text(x, len(AUD) + 0.75, lab, ha="center", va="center", fontsize=6.8, weight="bold", color=INK)
    ax.text(0.5, len(AUD) + 0.75, "Domain", fontsize=7.4, weight="bold", va="center")
    ax.text(14, len(AUD) + 0.75, "Report", fontsize=7.4, weight="bold", va="center")
    ax.text(38, len(AUD) + 0.75, "Design", fontsize=7.4, weight="bold", va="center")
    prev = None
    for i, r in enumerate(AUD):
        y = len(AUD) - 1 - i
        if i % 2 == 0:
            ax.add_patch(Rectangle((0, y - 0.45), 100, 0.9, fc=PALE, ec="none", zorder=0))
        if r["domain"] != prev:
            ax.text(0.5, y, r["domain"], fontsize=7.4, weight="bold", color=dom_col[r["domain"]], va="center")
            prev = r["domain"]
        ax.text(14, y, r["report"], fontsize=7.4, va="center")
        ax.text(38, y, r["design"], fontsize=7.4, va="center", color=GRAY)
        for x, (k, _) in zip(cols, FLAGS):
            on = int(r[k]) == 1
            ax.scatter([x], [y], s=55, marker="o", facecolor=TEAL if on else "white",
                       edgecolor=TEAL if on else "#92A4B0", linewidth=1.1, zorder=3)
    ax.plot([0, 100], [-0.75, -0.75], color=INK, lw=0.8)
    ax.text(0.5, -1.25, "Reports with documented measure", fontsize=7.4, weight="bold", va="center")
    for x, (k, _) in zip(cols, FLAGS):
        ax.text(x, -1.25, str(counts[k]), ha="center", va="center", fontsize=8.5, weight="bold", color=TEAL)
    save(fig, "audit")




# ## 3. Change versus direct comparisons
# The two sets of coefficients share a control. Preserve the four reported marginal standard errors.

step("Section 3: tutor contrasts")
B, T = MATH["GPT Base"], MATH["GPT Tutor"]
H_a = T["practice"] - B["practice"]
H_u = T["exam"] - B["exam"]
dG = (T["exam"] - T["practice"]) - (B["exam"] - B["practice"])
check("identity G_2 - G_1 = H_u - H_a", abs(dG - (H_u - H_a)) < 1e-12)
print(f"  Tutor minus Base: practice {H_a:.1f}, exam {H_u:.1f}, difference in changes {dG:.1f}")

RHOS = [-1, 0, 0.5, 0.8, 1]
change_rows = []
for arm, m in MATH.items():
    G = m["exam"] - m["practice"]
    for rho in RHOS:
        se = se_change(m["se_practice"], m["se_exam"], rho)
        lo, hi = ci(G, se)
        change_rows.append({"arm": arm, "rho": rho, "G": G, "SE": se, "low95": lo, "high95": hi})
    print(f"  {arm}: G = {G:.1f}; SE at rho 0/.5/.8 = " +
          "/".join(f"{se_change(m['se_practice'], m['se_exam'], r):.2f}" for r in (0, .5, .8)))
check("both advantages contract under every correlation",
      all(r["high95"] < 0 for r in change_rows))

# worst-case (triangle-inequality) intervals for Tutor minus Base
wc = {"practice": B["se_practice"] + T["se_practice"],
      "exam": B["se_exam"] + T["se_exam"],
      "change": B["se_practice"] + T["se_practice"] + B["se_exam"] + T["se_exam"]}
worst = {k: ci(v, wc[k]) for k, v in [("practice", H_a), ("exam", H_u), ("change", dG)]}
for k, (lo, hi) in worst.items():
    print(f"  worst-case 95% interval, {k:8s}: [{lo:.2f}, {hi:.2f}]")
r_star = (B["se_exam"]**2 + T["se_exam"]**2 - (H_u / Z95)**2) / (2 * B["se_exam"] * T["se_exam"])
print(f"  exam lower limit > 0 when r > {r_star:.4f}")

# equivalence and direction labels for each unaided contrast
MARGINS, MULTS = [1, 2, 3, 5], [Z90, Z95, 2.10]
decision_rows = []
for arm, m in MATH.items():
    for z in MULTS:
        lo, hi = ci(m["exam"], m["se_exam"], z)
        for d in MARGINS:
            decision_rows.append({"arm": arm, "multiplier": z, "margin": d,
                                  "low": lo, "high": hi, "state": classify(lo, hi, d)})
lab90 = {(r["arm"], r["margin"]): r["state"] for r in decision_rows if r["multiplier"] == Z90}
for d in MARGINS:
    print(f"  margin {d}: Base {lab90[('GPT Base', d)]:10s} Tutor {lab90[('GPT Tutor', d)]}")
RESULTS["tutor"] = {"H_a": H_a, "H_u": H_u, "dG": dG, "worst_case_95": worst, "r_star": r_star,
                    "changes": change_rows, "decisions": decision_rows}

if PLOTS:
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw={"width_ratios": [1.35, 1]})
    for (arm, m), col in zip(MATH.items(), [RED, TEAL]):
        x, y = m["practice"], m["exam"]
        a1.errorbar(x, y, xerr=Z95 * m["se_practice"], yerr=Z95 * m["se_exam"], fmt="o", color=col,
                    ms=5, capsize=0, lw=1.6)
        a1.annotate(arm, (x, y), xytext=(-52, -16) if x < 20 else (6, 8), textcoords="offset points",
                    color=col, weight="bold", fontsize=7.6)
    a1.axhline(0, color=GRAY, lw=0.8); a1.set_xlim(0, 46); a1.set_ylim(-11, 5)
    a1.set_xlabel("Practice: difference from control (points)")
    a1.set_ylabel("Exam: difference from control (points)")
    a1.set_title("A   Assisted and unaided contrasts", loc="left", weight="bold", color=INK)
    a1.annotate("", xy=(T["practice"], T["exam"] + 0.1), xytext=(B["practice"], B["exam"] + 0.1),
                arrowprops=dict(arrowstyle="->", color=GRAY, lw=0.8, ls="--"))
    a1.text(24.5, -4.9, f"$H_a$ = {H_a:.1f}\n$H_u$ = {H_u:.1f}", fontsize=7.2, color=GRAY)
    st_col = {"equivalent": TEAL, "uncertain": "#8A9BAA", "deficit": RED, "benefit": BLUE}
    a2.set_xlim(0, 3); a2.set_ylim(-0.95, len(MARGINS) - 0.3); a2.axis("off")
    a2.set_title("B   Exam classification (90% interval)", loc="left", weight="bold", color=INK)
    for j, arm in enumerate(MATH):
        a2.text(1.25 + j * 1.05, len(MARGINS) - 0.65, arm.replace("GPT ", ""), ha="center",
                weight="bold", fontsize=7.6)
    for i, d in enumerate(MARGINS):
        y = len(MARGINS) - 1.4 - i
        a2.text(0.15, y, f"$\\delta$ = {d}", va="center", fontsize=7.6)
        for j, arm in enumerate(MATH):
            s_ = lab90[(arm, d)]
            a2.add_patch(FancyBboxPatch((0.78 + j * 1.05, y - 0.32), 0.94, 0.64,
                         boxstyle="round,pad=0,rounding_size=0.06", fc=st_col[s_], ec="none"))
            a2.text(1.25 + j * 1.05, y, s_.title(), ha="center", va="center", color="white",
                    fontsize=7.2, weight="bold")
    fig.tight_layout(w_pad=1.2)
    save(fig, "math")




# ## 4. Sensitivity to dependence
# The rectangle combines two marginal intervals. Its joint coverage need not equal 95%.

step("Section 4: covariance sensitivity and ranking-disagreement map")
r_grid = np.linspace(-1, 1, 401)
se_hu = np.sqrt(B["se_exam"]**2 + T["se_exam"]**2 - 2 * r_grid * B["se_exam"] * T["se_exam"])
lo_hu, hi_hu = H_u - Z95 * se_hu, H_u + Z95 * se_hu
frac_pos = float(np.mean(lo_hu > 0))
print(f"  exam interval excludes zero for {100*frac_pos:.1f}% of the admissible r range (r > {r_star:.4f})")
print(f"  at r = 0: SE = {math.hypot(B['se_exam'], T['se_exam']):.3f}, "
      f"z = {H_u/math.hypot(B['se_exam'], T['se_exam']):.3f}")
# information needed: factor by which both SEs must shrink so the r = -1 interval excludes zero
k_needed = Z95 * (B["se_exam"] + T["se_exam"]) / H_u
print(f"  SEs would need to shrink by a factor {k_needed:.2f} (sample about {k_needed**2:.2f}x larger) "
      "for the exam ordering to hold under every covariance")
RESULTS["covariance"] = {"r_star": r_star, "share_of_r_range_excluding_zero": frac_pos,
                         "se_shrink_factor_for_all_r": k_needed,
                         "sample_multiplier_for_all_r": k_needed**2}

if PLOTS:
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.95))
    a1.fill_between(r_grid, lo_hu, hi_hu, color=TEAL, alpha=0.18, lw=0)
    a1.plot(r_grid, lo_hu, color=TEAL, lw=1.2); a1.plot(r_grid, hi_hu, color=TEAL, lw=1.2)
    a1.axhline(H_u, color=TEAL, lw=1.6, ls="-")
    a1.axhline(0, color=GRAY, lw=0.8)
    a1.axvline(r_star, color=RED, lw=0.9, ls="--")
    a1.text(r_star + 0.04, 10.6, f"$r^*$ = {r_star:.3f}", color=RED, fontsize=7.4)
    a1.text(-0.97, -4.1, "lower limit below 0", color=GRAY, fontsize=7)
    a1.text(0.32, -2.2, "lower limit above 0", color=TEAL, fontsize=7)
    a1.set_xlim(-1, 1); a1.set_ylim(-4.8, 12.5)
    a1.set_xlabel("Correlation $r$ of the two exam coefficients")
    a1.set_ylabel("Tutor minus Base, exam (points)")
    a1.set_title("A   Exam ordering depends on $r$", loc="left", weight="bold", color=INK)

    L = 40
    xx = np.linspace(-L, L, 2)
    # disagreement: (H_u > 0 and H_a > H_u) or (H_u < 0 and H_a < H_u)
    a2.add_patch(Polygon([(0, 0), (L, 0), (L, L)], fc=GOLD, alpha=0.2, ec="none"))
    a2.add_patch(Polygon([(0, 0), (-L, 0), (-L, -L)], fc=GOLD, alpha=0.2, ec="none"))
    a2.plot(xx, xx, color=GRAY, lw=0.8, ls=":")
    a2.axhline(0, color=GRAY, lw=0.8); a2.axvline(0, color=GRAY, lw=0.5)
    (plo, phi), (elo, ehi) = worst["practice"], worst["exam"]
    a2.add_patch(Rectangle((plo, elo), phi - plo, ehi - elo, fc="none", ec=TEAL, lw=1.1, ls="--"))
    a2.plot([H_a], [H_u], "o", color=TEAL, ms=5)
    a2.annotate("observed\n(worst-case box)", (H_a, H_u), xytext=(-2, 22), textcoords="data",
                fontsize=7, color=TEAL, arrowprops=dict(arrowstyle="-", color=TEAL, lw=0.6))
    a2.text(-27, -9, "rankings\ndisagree", color=GOLD, fontsize=7.4, weight="bold", ha="center")
    a2.text(-20, 18, "rankings agree", color=GRAY, fontsize=7.4, ha="center")
    a2.text(22, -22, "rankings agree", color=GRAY, fontsize=7.4, ha="center")
    a2.text(31, 34.5, "$H_u=H_a$", color=GRAY, fontsize=7, rotation=45, ha="center")
    a2.set_xlim(-L, L); a2.set_ylim(-L, L)
    a2.set_xlabel("$H_a$: practice difference (points)")
    a2.set_ylabel("$H_u$: exam difference (points)")
    a2.set_title("B   Change ranking vs exam ranking", loc="left", weight="bold", color=INK)
    fig.tight_layout(w_pad=1.6)
    save(fig, "covariance")




# ## 5. Tutor objective
# The lower envelope protects a fixed direction simultaneously across weights. Bisection resolves the independence crossing below the original 0.001 grid.

step("Section 5: weighted objectives")
lam = np.linspace(0, 1, 1001)
delta = lam * H_a + (1 - lam) * H_u
sd_wc = lam * wc["practice"] + (1 - lam) * wc["exam"]
sd_ind = np.sqrt(lam**2 * (B["se_practice"]**2 + T["se_practice"]**2)
                 + (1 - lam)**2 * (B["se_exam"]**2 + T["se_exam"]**2))
lam_wc = (Z95 * wc["exam"] - H_u) / ((H_a - H_u) - Z95 * (wc["practice"] - wc["exam"]))
def ind_limit(t):
    return t*H_a+(1-t)*H_u-Z95*math.hypot(t*B['se_practice'],t*T['se_practice'],(1-t)*B['se_exam'],(1-t)*T['se_exam'])
left,right=0.,1.
assert ind_limit(left)<0<ind_limit(right)
for _ in range(60):
    mid=(left+right)/2
    if ind_limit(mid)>0:right=mid
    else:left=mid
lam_ind=right
check("worst-case threshold agrees with the grid",
      abs(lam_wc - lam[np.argmax(delta - Z95 * sd_wc > 0)]) < 2e-3)
print(f"  Tutor preferred under every covariance once lambda > {lam_wc:.7f}")
print(f"  under independence of the four coefficients: lambda > {lam_ind:.7f}")
print(f"  ranking by G is equivalent to weights (-1, +1) on (practice, exam): outside [0, 1]")
RESULTS["weighted"] = {"lambda_worst_case": lam_wc, "lambda_independence": lam_ind}

if PLOTS:
    fig, ax = plt.subplots(figsize=(4.6, 2.75))
    ax.fill_between(lam, delta - Z95 * sd_wc, delta + Z95 * sd_wc, color=TEAL, alpha=0.14, lw=0,
                    label="95% band, any covariance")
    ax.fill_between(lam, delta - Z95 * sd_ind, delta + Z95 * sd_ind, color=TEAL, alpha=0.28, lw=0,
                    label="95% band, independence")
    ax.plot(lam, delta, color=TEAL, lw=1.8, label=r"$\Delta(\lambda)$, Tutor minus Base")
    ax.axhline(0, color=GRAY, lw=0.8)
    ax.axvline(lam_wc, color=RED, lw=0.9, ls="--")
    ax.text(lam_wc + 0.015, 33, f"$\\lambda^*$ = {lam_wc:.3f}", color=RED, fontsize=7.4)
    ax.set_xlim(0, 1); ax.set_ylim(-4, 38)
    ax.set_xlabel(r"Weight $\lambda$ on assisted practice (exam weight $1-\lambda$)")
    ax.set_ylabel("Weighted difference (points)")
    ax.legend(loc="lower right", frameon=False)
    save(fig, "weighted")




# ## 6. Conditional decision accuracy
# Two clustering scenarios are benchmarks. See section 10 for attainable limits under unknown allocation.

step("Section 6: advice cues")
ARMS = list(ADV)
c = {j: ADV[j]["correct_accept"] / 100 for j in ARMS}
b = {j: 1 - ADV[j]["incorrect_accept"] / 100 for j in ARMS}
n_cell = {j: ADV[j]["participants"] * ADV[j]["items_per_type"] for j in ARMS}
m_items = int(ADV["Control"]["items_per_type"])

def Q(j, p):
    return 100 * ((1 - p) * c[j] + p * b[j])

def best(p):
    return max(ARMS, key=lambda j: Q(j, p))

def p_eff(p, k):
    return k * p / (1 - p + k * p)

# switch points on the upper envelope
switches = []
for i, j in itertools.combinations(ARMS, 2):
    den = (c[i] - c[j]) + (b[j] - b[i])
    if abs(den) > 1e-12:
        p0 = (c[i] - c[j]) / den
        if 0 < p0 < 1 and Q(i, p0) >= Q(best(p0), p0) - 1e-9:
            switches.append((i, j, p0))
            print(f"  envelope switch {i:8s} -> {j:8s} at p = {p0:.4f}")
check("preferred cue at p = 0, 0.12, 0.5 is Control, Source, Both",
      [best(p) for p in (0, .12, .5)] == ["Control", "Source", "Both"])
check("Warning is dominated by Both on both conditional rates",
      c["Both"] >= c["Warning"] and b["Both"] >= b["Warning"])
pk_example = p_eff(0.05, 5)
print(f"  p = 0.05, k = 5 -> effective prevalence {pk_example:.4f}, preferred cue {best(pk_example)}")

utility_rows = [{"p": p, **{j: Q(j, p) for j in ARMS}, "winner": best(p)}
                for p in np.round(np.linspace(0, 1, 1001), 3)]

# clustering sensitivity for the differences from control
def diff_band(j, p, icc):
    deff = 1 + (m_items - 1) * icc
    v = lambda q, n: q * (1 - q) * deff / n
    var = ((1 - p)**2 * (v(c[j], n_cell[j]) + v(c["Control"], n_cell["Control"]))
           + p**2 * (v(b[j], n_cell[j]) + v(b["Control"], n_cell["Control"])))
    est = Q(j, p) - Q("Control", p)
    return est, 100 * Z95 * math.sqrt(var)

p_grid = np.linspace(0, 0.6, 601)
resolved = {}
for j in ("Source", "Both"):
    for icc in (0.0, 0.3):
        est = np.array([diff_band(j, p, icc)[0] for p in p_grid])
        hw = np.array([diff_band(j, p, icc)[1] for p in p_grid])
        unresolved = p_grid[(est - hw <= 0) & (est + hw >= 0)]
        rng = (float(unresolved.min()), float(unresolved.max())) if unresolved.size else None
        resolved[(j, icc)] = rng
        print(f"  {j:6s} vs Control, ICC {icc}: ordering unresolved for p in "
              f"{'none' if rng is None else f'[{rng[0]:.3f}, {rng[1]:.3f}]'}")
RESULTS["advice"] = {"switches": switches, "effective_prevalence_p05_k5": pk_example,
                     "unresolved_ranges": {f"{j} ICC={icc}": v for (j, icc), v in resolved.items()}}

if PLOTS:
    cue_col = {"Control": INK, "Source": GOLD, "Warning": RED, "Both": TEAL}
    fig = plt.figure(figsize=(7.2, 5.0))
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1], hspace=0.55, wspace=0.32)
    a1 = fig.add_subplot(gs[0, 0]); a2 = fig.add_subplot(gs[0, 1]); a3 = fig.add_subplot(gs[1, :])

    pp = np.linspace(0, 0.5, 501)
    for j in ARMS:
        a1.plot(pp, [Q(j, p) for p in pp], color=cue_col[j], lw=1.8, label=j)
    for i, j, p0 in switches:
        a1.axvline(p0, color=GRAY, lw=0.7, ls=":")
        a1.text(p0 + (0.004 if p0 > 0.12 else -0.004), 84.4, f"{100*p0:.1f}%",
                ha="left" if p0 > 0.12 else "right", fontsize=6.8, color=GRAY)
    a1.set_xlim(0, 0.5); a1.set_ylim(67, 84)
    a1.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    a1.set_xlabel("Share of incorrect answers $p$"); a1.set_ylabel("Correct decisions (%)")
    a1.set_title("A   Expected accuracy, equal costs", loc="left", weight="bold", color=INK, pad=12)
    a1.legend(frameon=False, ncol=2, loc="lower left")
    a1.plot([0.5], [Q("Both", 0.5)], marker="*", color=TEAL, ms=9)
    a1.annotate("administered\nmix", (0.5, Q("Both", 0.5)), xytext=(0.36, 81.2), fontsize=6.6,
                color=TEAL, arrowprops=dict(arrowstyle="-", color=TEAL, lw=0.6))

    P = np.linspace(0.001, 0.6, 360)
    K = np.logspace(np.log10(0.2), np.log10(20), 300)
    idx = {j: i for i, j in enumerate(ARMS)}
    Z = np.array([[idx[best(p_eff(p, k))] for p in P] for k in K])
    cmap = matplotlib.colors.ListedColormap([cue_col[j] for j in ARMS])
    a2.pcolormesh(P, K, Z, cmap=cmap, vmin=-0.5, vmax=len(ARMS) - 0.5, shading="auto", alpha=0.85,
                  rasterized=True)
    a2.set_yscale("log"); a2.set_xlim(0, 0.6)
    a2.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    a2.set_yticks([0.2, 0.5, 1, 2, 5, 10, 20]); a2.set_yticklabels(["0.2", "0.5", "1", "2", "5", "10", "20"])
    a2.set_xlabel("Share of incorrect answers $p$"); a2.set_ylabel("Cost ratio $k$")
    a2.set_title("B   Preferred cue by prevalence and cost", loc="left", weight="bold", color=INK, pad=12)
    a2.plot([0.5], [1], marker="*", color="white", ms=10, mec=INK, mew=0.6)
    a2.plot([0.05], [5], marker="o", color="white", ms=5, mec=INK, mew=0.6)
    from matplotlib.patches import Patch
    a2.legend(handles=[Patch(fc=cue_col[j], alpha=0.85, label=j) for j in ("Control", "Source", "Both")]
              + [Line2D([], [], marker="*", ls="", color="white", mec=INK, ms=9, label="administered"),
                 Line2D([], [], marker="o", ls="", color="white", mec=INK, ms=5, label="$p$=5%, $k$=5")],
              loc="upper right", fontsize=6.6, framealpha=0.92, edgecolor="none")

    for j, col in (("Source", GOLD), ("Both", TEAL)):
        est = np.array([diff_band(j, p, 0.0)[0] for p in p_grid])
        for icc, alpha in ((0.3, 0.15), (0.0, 0.32)):
            hw = np.array([diff_band(j, p, icc)[1] for p in p_grid])
            a3.fill_between(p_grid, est - hw, est + hw, color=col, alpha=alpha, lw=0)
        a3.plot(p_grid, est, color=col, lw=1.6, label=f"{j} minus Control")
    a3.axhline(0, color=GRAY, lw=0.8)
    a3.set_xlim(0, 0.6); a3.set_ylim(-8, 17)
    a3.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    a3.set_xlabel("Share of incorrect answers $p$")
    a3.set_ylabel("Difference (points)")
    a3.set_title("C   Is the ordering resolved? 95% bands, ICC = 0 (dark) and 0.3 (light)",
                 loc="left", weight="bold", color=INK)
    a3.legend(frameon=False, loc="upper left")
    save(fig, "advice")




# ## 7. Optional external archive
# Skipped by default. The local file must be explicitly selected via AFTER_TRIAL_FILE in Datasets/Xing_2026_AI_Cues/. Check field mappings first. The bootstrap is exploratory. DEMO is synthetic and must never be used as observed evidence.

step("Section 7: optional participant-level reanalysis")
XING_DIR = DATASETS / "Xing_2026_AI_Cues"
XING_FILE = os.getenv("AFTER_TRIAL_FILE")
COL = {"participant": "participant_id", "condition": "condition",
       "correct": "answer_correct", "accept": "accepted"}
CONDITION_MAP = {}          # e.g. {"control": "Control", "source": "Source", ...}
N_BOOT, SEED, DEMO = 2000, 20261216, False

def load_trials():
    if DEMO:
        rng = np.random.default_rng(SEED)
        rows = []
        for j in ARMS:
            for pid in range(int(ADV[j]["participants"])):
                shift = rng.normal(0, 0.9)                # person-level acceptance tendency
                for corr, base in ((1, c[j]), (0, 1 - b[j])):
                    logit = math.log(base / (1 - base)) + shift
                    pr = 1 / (1 + math.exp(-logit))
                    for _ in range(m_items):
                        rows.append((f"{j}-{pid}", j, corr, int(rng.random() < pr)))
        return rows, "simulated (DEMO)"
    if not XING_FILE:return None,"no trial file explicitly selected"
    if not XING_DIR.exists():
        return None, f"folder {XING_DIR} not found"
    files = [XING_DIR / XING_FILE] if XING_FILE else sorted(XING_DIR.glob("*.csv"))
    if not files or not files[0].exists():
        return None, f"no CSV file in {XING_DIR}"
    with files[0].open(encoding="utf8") as f:
        rd = csv.DictReader(f)
        missing = [v for v in COL.values() if v not in rd.fieldnames]
        if missing:
            return None, f"columns {missing} not in {files[0].name}; available: {rd.fieldnames}"
        rows = [(r[COL["participant"]], CONDITION_MAP.get(r[COL["condition"]], r[COL["condition"]]),
                 float(r[COL["correct"]]), float(r[COL["accept"]])) for r in rd]
    return rows, files[0].name

trials, origin = load_trials()
if trials is None:
    print(f"  skipped: {origin}")
    print("  (download the trial-level file from doi:10.5281/zenodo.21930691 to enable this section)")
    RESULTS["participant_level"] = None
else:
    step(f"  {len(trials)} trials loaded from {origin}")
    by = {}
    for pid, cond, corr, acc in trials:
        d = by.setdefault(cond, {}).setdefault(pid, [0, 0, 0, 0])  # acc|correct, n correct, rej|wrong, n wrong
        if corr:
            d[0] += acc; d[1] += 1
        else:
            d[2] += 1 - acc; d[3] += 1
    if set(by)!=set(ARMS) or any(r[2] not in (0,1) or r[3] not in (0,1) for r in trials):
        raise ValueError('Check condition labels and binary codes')
    for arm,people in by.items():
        if len(people)!=int(ADV[arm]['participants']) or any(v[1]!=m_items or v[3]!=m_items for v in people.values()):
            raise ValueError('Unexpected arm size or responses per participant')
    conds=list(ARMS)
    def rates(people):
        a = np.array(people, float)
        return a[:, 0].sum() / a[:, 1].sum(), a[:, 2].sum() / a[:, 3].sum()
    point = {j: rates(list(by[j].values())) for j in conds}
    for j in conds:
        print(f"  {j:8s} accept|correct {100*point[j][0]:.1f}  reject|wrong {100*point[j][1]:.1f}")
    # ICC of acceptance on correct items (one-way ANOVA estimator, averaged over arms)
    icc_list = []
    for j in conds:
        props = np.array([v[0] / v[1] for v in by[j].values() if v[1] > 0])
        mbar = np.mean([v[1] for v in by[j].values()])
        pbar = point[j][0]
        msb = mbar * props.var(ddof=1)
        msw = np.mean(props * (1 - props)) * mbar / (mbar - 1)
        icc_list.append((msb - msw) / (msb + (mbar - 1) * msw))
    icc_hat = float(np.mean(icc_list))
    print(f"  estimated ICC (acceptance of correct answers): {icc_hat:.3f}")
    rng = np.random.default_rng(SEED)
    keys = {j: list(by[j]) for j in conds}
    boot_sw, boot_q = [], []
    for rep in range(N_BOOT):
        bp = {}
        for j in conds:
            pick = rng.integers(0, len(keys[j]), len(keys[j]))
            bp[j] = rates([by[j][keys[j][i]] for i in pick])
        if "Source" in bp and "Control" in bp:
            dc = bp["Control"][0] - bp["Source"][0]; db = bp["Source"][1] - bp["Control"][1]
            p0 = dc / (dc + db) if dc + db != 0 else np.nan
            boot_sw.append(p0 if dc>0 and db>0 and 0 < p0 < 1 else np.nan)
        boot_q.append({j: 100 * (0.9 * bp[j][0] + 0.1 * bp[j][1]) for j in conds})
        if (rep + 1) % 500 == 0:
            step(f"  bootstrap {rep+1}/{N_BOOT}")
    sw = np.array(boot_sw)
    defined = float(np.mean(~np.isnan(sw)))
    lo, hi = np.nanpercentile(sw, [2.5, 97.5]) if defined > 0 else (np.nan, np.nan)
    print(f"  share of bootstrap samples with a pairwise Control->Source crossing inside (0, 1): {defined:.2f}")
    p_src = np.mean([q["Source"] > q["Control"] for q in boot_q])
    print(f"  switch prevalence among those samples: 2.5-97.5 percentiles [{lo:.3f}, {hi:.3f}]")
    print(f"  bootstrap share with Source ahead of Control at p = 0.10: {p_src:.2f}")
    RESULTS["participant_level"] = {"origin": origin, "icc": icc_hat, "switch_defined_share": defined, "switch_percentiles": [lo, hi],
                                    "share_source_ahead_p10": p_src, "demo": DEMO}



# ## 8. Social outcomes
# Continuation rates describe different activities.

step("Section 8: social connection")
for r in SOC:
    print(f"  {r['contrast']:20s} b = {float(r['b']):+.2f}  [{float(r['low95']):+.2f}, {float(r['high95']):+.2f}]")
cont = {"Peer arm:\nmessaged assigned peer": 33, "Chatbot arm:\nkept using the bot": 14}
if PLOTS:
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.3), gridspec_kw={"width_ratios": [1.6, 1]})
    for i, r in enumerate(SOC):
        y = len(SOC) - 1 - i
        est, lo, hi = float(r["b"]), float(r["low95"]), float(r["high95"])
        col = TEAL if hi < 0 else GRAY
        a1.plot([lo, hi], [y, y], color=col, lw=2)
        a1.plot([est], [y], "o", color=col, ms=5.5)
        a1.text(0.205, y, f"{est:+.2f} [{lo:+.2f}, {hi:+.2f}]", va="center", fontsize=7.2, color=INK)
    a1.axvline(0, color=GRAY, lw=0.8)
    a1.set_yticks(range(len(SOC))); a1.set_yticklabels([r["contrast"] for r in SOC][::-1])
    a1.set_xlim(-0.3, 0.2); a1.set_ylim(-0.6, len(SOC) - 0.4)
    a1.set_xlabel("Adjusted difference in loneliness (lower = less lonely)")
    a1.set_title("A   Two-week loneliness contrasts", loc="left", weight="bold", color=INK)
    a1.spines["left"].set_visible(False); a1.tick_params(axis="y", length=0)
    a2.barh(range(2), list(cont.values())[::-1], color=[GOLD, BLUE], height=0.55)
    for i, v in enumerate(list(cont.values())[::-1]):
        a2.text(v + 1, i, f"{v}%", va="center", fontsize=7.6, weight="bold")
    a2.set_yticks(range(2)); a2.set_yticklabels(list(cont)[::-1], fontsize=7)
    a2.set_xlim(0, 45); a2.set_xlabel("Continued in optional week (%)")
    a2.set_title("B   Different activities", loc="left", weight="bold", color=INK)
    a2.spines["left"].set_visible(False); a2.tick_params(axis="y", length=0)
    fig.tight_layout(w_pad=2.5)
    save(fig, "social")




# ## 9. Export aggregate analyses

step("Section 9: export")
def write_csv(name, rows):
    with (DAT / f"{name}.csv").open("w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()})
    step(f"  Data/{name}.csv ({len(rows)} rows)")
write_csv("changes", change_rows)
write_csv("decisions", decision_rows)
write_csv("utility", utility_rows)

tab_math = "\n".join(
    f"{arm} & {m['practice']:.1f} ({m['se_practice']:.1f}) & ${m['exam']:.1f}$ ({m['se_exam']:.1f}) & "
    f"${m['exam']-m['practice']:.1f}$ & " +
    " & ".join(f"{se_change(m['se_practice'], m['se_exam'], r):.2f}" for r in (0, .5, .8)) + r" \\"
    for arm, m in MATH.items())
tab_adv = "\n".join(
    f"{j} & {100*c[j]:.0f} & {100*b[j]:.0f} & " + " & ".join(f"{Q(j, p):.2f}" for p in (.05, .12, .5)) + r" \\"
    for j in ARMS)
(TAB / "tab_math_body.tex").write_text(tab_math + "\n", encoding="utf8")
(TAB / "tab_advice_body.tex").write_text(tab_adv + "\n", encoding="utf8")
print(tab_math); print(tab_adv)

def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    return o
RESULTS["checks"] = [{"check": d, "passed": ok} for d, ok in CHECKS]
(WORK / "results.json").write_text(json.dumps(jsonable(RESULTS), indent=2), encoding="utf8")
step("  results.json written")


print(f"\n{sum(ok for _, ok in CHECKS)} of {len(CHECKS)} checks passed")
step("Done")


# ## 10. Two response totals and exact variance endpoints
# Every participant supplies an integer pair of successes. We search only triangles with determinant ±1. The maximizing profile fills the two columns in the same order. The outputs give endpoints for a statistic conditional on printed totals, not exact confidence levels. The proof is in the article.
# 
# ### 10.1 Geometry and exhaustive tests

"""H. Hamam | Exact finite allocation bounds, two types of fixed-length trials."""
from collections import Counter
from itertools import product
from math import sqrt, hypot
from pathlib import Path
import csv,json

def extremes(n,m,A,B):
    """Return all candidate minimizing histograms and a universal maximizing histogram.
    A and B count successes in the two blocks. Keys are (x,y), values are frequencies.
    """
    if not all(type(k) is int for k in (n,m,A,B)) or n<2 or m<1 or not(0<=A<=m*n and 0<=B<=m*n):
        raise ValueError("Expected integer n>=2, m>=1 and totals in [0,nm]")
    pts=list(product(range(m+1),repeat=2))
    hist=set()
    for i,(x,y) in enumerate(pts):
        U,V=A-n*x,B-n*y
        for j in range(i+1,len(pts)):
            h,k=pts[j][0]-x,pts[j][1]-y
            cross=h*V-k*U
            if abs(cross)>n:continue
            for a,b in pts[j+1:]:
                d=h*(b-y)-k*(a-x)
                if abs(d)!=1:continue
                r=cross*d
                s=(U*(b-y)-V*(a-x))*d
                if min(r,s,n-r-s)>=0:
                    hist.add(tuple((u,v) for u,v in zip((pts[i],pts[j],(a,b)),(n-r-s,s,r)) if v))
    def fill(t):return [min(m,max(0,t-i*m)) for i in range(n)]
    high=Counter(zip(fill(A),fill(B)))
    low=[dict(z) for z in sorted(hist)]
    if not low:raise ArithmeticError('No primitive triangle found')
    for w in low+[high]:
        assert sum(w.values())==n and all(sum(t[i]*v for t,v in w.items())==q for i,q in enumerate((A,B)))
    return low,high

def ss(w,a,b):
    return sum(v*(a*x+b*y)**2 for (x,y),v in w.items())

def solve(model,j,den=100):
    """Integer weights den-j, j. Return percent mean, endpoints of SE and witnesses."""
    n,m,A,B,candidates,high=model
    if not (0<=j<=den and den>0):raise ValueError("Invalid weights")
    a,b=den-j,j
    low=min(candidates,key=lambda w:ss(w,a,b))
    S=a*A+b*B
    def se(w):
        return 100*sqrt((n*ss(w,a,b)-S*S)/(n-1))/(n*m*den)
    return 100*S/(n*m*den),se(low),se(high),low,high

def model(n,m,A,B):
    return n,m,A,B,*extremes(n,m,A,B)

def verify():
    """Independent enumeration of every ordered assignment in small rectangles."""
    tests=allocs=0
    for n,m in [(2,1),(3,2),(4,2),(3,3)]:
        samples={}
        for pairs in product(list(product(range(m+1),repeat=2)),repeat=n):
            key=tuple(map(sum,zip(*pairs)))
            samples.setdefault(key,[]).append(pairs)
            allocs+=1
        for (A,B),group in samples.items():
            low,high=extremes(n,m,A,B)
            for j in range(11):
                values=[sum(((10-j)*x+j*y)**2 for x,y in pairs) for pairs in group]
                assert min(values)==min(ss(w,10-j,j) for w in low)
                assert max(values)==ss(high,10-j,j)
                tests+=1
    print('Ordered allocations:',allocs,' | margin-weight cases:',tests)
    return tests,allocs



# ### 10.2 Run the sharp bounds and compare them with the clustering scenarios
# An allocation at a lower endpoint need not minimize variance at other error rates. The upper allocation works for all weights.

def tutor(rows):
    B,T=[list(map(float,r[1:])) for r in rows]
    a,u=T[0]-B[0],T[2]-B[2]
    sa,su=B[1]+T[1],B[3]+T[3]
    z=1.959964
    def cutoff(err):
        L=a-2*err-z*(sa+2*err)
        R=u-2*err-z*(su+2*err)
        if min(L,R)>0:return 0.
        if L<=0:raise ValueError('Expected positive practice endpoint')
        return -R/(L-R)
    def ind(t):
        return t*a+(1-t)*u-z*hypot(t*T[1],t*B[1],(1-t)*T[3],(1-t)*B[3])
    lo,hi=0.,1.
    assert ind(lo)<0<ind(hi)
    for _ in range(60):
        mid=(lo+hi)/2
        if ind(mid)>0:hi=mid
        else:lo=mid
    return dict(practice=a,exam=u,cutoff=cutoff(0),rounding_cutoff=cutoff(.05),independent=hi)

def run(inputs,out):
    out.mkdir(exist_ok=True,parents=True)
    def rows(name):return list(csv.reader(inputs[name].splitlines()))[1:]
    vals=tutor(rows('math'))
    print('Tutor analysis',vals)
    models={}
    for name,c,e,n,m in rows('advice'):
        n,m=int(n),int(m)
        x,y=int(c)*n*m,(100-int(e))*n*m
        if x%100 or y%100:raise ValueError('Supply integer-compatible percentages')
        models[name]=model(n,m,x//100,y//100)
    witness=[];summary=[]
    for j in range(101):
        q={k:solve(v,j) for k,v in models.items()}
        for arm,(mean,low,high,L,H) in q.items():
            for mode,w in [('min',L),('max',H)]:
                for (x,y),count in w.items():witness.append([arm,j,mode,x,y,count])
            if arm=='Control':continue
            base=q['Control']
            gap=mean-base[0]
            s,t=hypot(low,base[1]),hypot(high,base[2])
            limits=gap-1.959964*s,gap-1.959964*t
            summary.append([arm,j,gap,s,t,*limits])
            if j==50:print(arm, 'gap, SE min/max, lower limits:',*[round(v,5) for v in summary[-1][2:]])
    for name,header,body in [('bounds','arm p_percent gap min_se max_se lower_at_min lower_at_max',summary),
                             ('witnesses','arm p_percent extreme x y frequency',witness)]:
        with (out/(name+'.csv')).open('w',newline='') as f:
            w=csv.writer(f);w.writerow(header.split());w.writerows(body)
    (out/'tutor.json').write_text(json.dumps(vals,indent=2))
    return summary


assert verify()==(2629,11402)
inputs={s:(DAT/(s+'.csv')).read_text() for s in ('math','advice')}
summary=run(inputs,WORK/'Derived')
assert len(summary)==303
if trials is not None:
    for condition,people in by.items():
        pairs=[(int(v[0]),int(v[2])) for v in people.values()]
        A,Btot=map(sum,zip(*pairs))
        mod=model(len(pairs),m_items,A,Btot)
        for pct in [0,10,50,100]:
            _,low,high,_,_=solve(mod,pct)
            scores=[((100-pct)*x+pct*y)/m_items for x,y in pairs]
            actual=float(np.std(scores,ddof=1)/np.sqrt(len(scores)))
            assert low-1e-8<=actual<=high+1e-8
            print(condition,pct,'observed SE in range',low,actual,high)
assert {r[0] for r in summary if r[1]==50 and r[-1]>0}=={'Both'}
assert abs(tutor(list(csv.reader(inputs['math'].splitlines()))[1:])['independent']-lam_ind)<1e-12
print('Rounding-safe lower bound (points)',9-195.9964*sqrt((.78*.22+.68*.32)/199))


# ### 10.3 Inspect a constructed response file
# Set arm and percent to inspect a different allocation. The entries are (accepted correct, rejected incorrect) followed by the number of people. These are possible profiles, not measured individuals.

arm, percent='Both',50
with (WORK/'Derived'/'witnesses.csv').open() as f:
    for r in csv.DictReader(f):
        if r['arm']==arm and int(r['p_percent'])==percent:
            print(r['extreme'],(r['x'],r['y']),'people:',r['frequency'])
"""H. Hamam | Vector rendering of the allocation sensitivity analysis."""
def draw(rows,output):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.colors import HexColor
    canvas=Canvas(str(output),pagesize=(610,264),invariant=1)
    canvas.setAuthor('H. Hamam')
    canvas.setTitle('Participant allocation and decision accuracy')
    def txt(x,y,v,size=11,bold=False,center=False):
        canvas.setFillColor(HexColor('#14314A'))
        canvas.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
        (canvas.drawCentredString if center else canvas.drawString)(x,y,str(v))
    def line(x,y,u,v,color='#A3B4C1',lw=.7):
        canvas.setStrokeColor(HexColor(color));canvas.setLineWidth(lw);canvas.line(x,y,u,v)
    txt(5,246,'Lower limit for the difference from no cue (percentage points)',13,True)
    for k,arm in enumerate(['Source','Warning','Both']):
        data=[r for r in rows if r[0]==arm]
        X=lambda j:34+194*k+1.78*j
        Y=lambda q:105+4.4*q
        txt(X(50),221,['Source only','Warning only','Both cues'][k],12,True,True)
        for y in [-10,0,10,20]:
            line(X(0),Y(y),X(100),Y(y),'#D6DEE6')
            if k==0:txt(4,Y(y)-4,y)
        path=canvas.beginPath()
        path.moveTo(X(0),Y(data[0][-2]))
        for r in data:path.lineTo(X(r[1]),Y(r[-2]))
        for r in reversed(data):path.lineTo(X(r[1]),Y(r[-1]))
        path.close()
        canvas.setFillColor(HexColor('#C6E5E2'));canvas.drawPath(path,stroke=0,fill=1)
        line(X(0),Y(0),X(100),Y(0),'#344E64',1)
        canvas.setDash(3,2);line(X(50),Y(-15),X(50),Y(24),'#52677B');canvas.setDash()
        for ix,col in [(-2,'#00766C'),(-1,'#9C4227')]:
            for a,b in zip(data,data[1:]):line(X(a[1]),Y(a[ix]),X(b[1]),Y(b[ix]),col,1.6)
        for j in [0,25,50,75,100]:txt(X(j),26,j,10,False,True)
    txt(307,5,'Incorrect answers (%)',11,True,True)
    canvas.save()

if find_spec('reportlab'):
    draw(summary, FIG/'bounds.pdf')
    print('Saved',FIG/'bounds.pdf')
else:print('ReportLab unavailable. Numerical results are complete.')


# ## 11. Manuscript consistency checks and backup
# Each value below is printed in the article. The cell recomputes it from the outputs of this run and stops if any differs beyond the precision shown in the text. It then copies the small result files to Google Drive when running in Colab.

step("Section 11: manuscript consistency checks")
tq = json.loads((WORK / "Derived" / "tutor.json").read_text())
with (WORK / "Derived" / "bounds.csv").open() as f:
    bnd = {(r["arm"], int(r["p_percent"])): {k: float(v) for k, v in r.items() if k not in ("arm", "p_percent")}
           for r in csv.DictReader(f)}
def near(a, b, tol):
    return abs(a - b) <= tol
quoted = [
    ("Simultaneous threshold on practice weight, printed inputs (0.156133)", tq["cutoff"], 0.156133, 5e-7),
    ("Threshold after allowing for rounding (0.180982)", tq["rounding_cutoff"], 0.180982, 5e-7),
    ("Pointwise crossing under independence (0.000378)", tq["independent"], 0.000378, 5e-7),
    ("Practice difference H_a (22.4)", tq["practice"], 22.4, 1e-9),
    ("Exam difference H_u (5.0)", tq["exam"], 5.0, 1e-9),
    ("Correlation threshold r* (0.004)", RESULTS["tutor"]["r_star"], 0.004, 5e-4),
]
for arm, gap, smin, smax, lmin, lmax in [("Source", 4.0, 0.206, 3.916, 3.596, -3.675),
                                         ("Warning", 5.0, 0.204, 4.106, 4.600, -3.048),
                                         ("Both", 10.0, 0.182, 3.976, 9.643, 2.208)]:
    r = bnd[(arm, 50)]
    quoted += [(f"Table 4 {arm}: difference {gap}", r["gap"], gap, 1e-9),
               (f"Table 4 {arm}: minimum SE {smin}", r["min_se"], smin, 5e-4),
               (f"Table 4 {arm}: maximum SE {smax}", r["max_se"], smax, 5e-4),
               (f"Table 4 {arm}: lower limit at minimum {lmin}", r["lower_at_min"], lmin, 5e-4),
               (f"Table 4 {arm}: lower limit at maximum {lmax}", r["lower_at_max"], lmax, 5e-4)]
lo_both = bnd[("Both", 50)]["gap"] - Z95 * bnd[("Both", 50)]["max_se"]
hi_both = bnd[("Both", 50)]["gap"] + Z95 * bnd[("Both", 50)]["max_se"]
quoted += [("Widest compatible interval for Both, lower end (2.21)", lo_both, 2.21, 5e-3),
           ("Widest compatible interval for Both, upper end (17.79)", hi_both, 17.79, 5e-3)]
rounding_lower = 9 - 100 * Z95 * math.sqrt((0.780 * 0.220 + 0.680 * 0.320) / 199)
quoted.append(("Rounding-robust lower limit for Both exceeds 0.33", rounding_lower > 0.33, True, 0))
quoted.append(("Exhaustive enumeration: 2,629 comparisons over 11,402 allocations", verify(), (2629, 11402), 0))
quoted.append(("Audit counts (5, 1, 5, 0)", [RESULTS["audit"]["counts"][k] for k in
              ("during", "same_session_unaided", "delayed_outcome", "verified_interval")], [5, 1, 5, 0], 0))
for desc, got, want, tol in quoted:
    ok = near(got, want, tol) if isinstance(want, float) and not isinstance(want, bool) else got == want
    check(f"{desc}: reproduced {got if not isinstance(got, float) else round(got, 6)}", ok)

RESULTS["checks"] = [{"check": d, "passed": ok} for d, ok in CHECKS]
(WORK / "results.json").write_text(json.dumps(jsonable(RESULTS), indent=2), encoding="utf8")
if DRIVE_OUT is not None:
    for sub in ("Figures", "Tables", "Data", "Derived"):
        if (WORK / sub).exists():
            shutil.copytree(WORK / sub, DRIVE_OUT / sub, dirs_exist_ok=True)
    shutil.copy2(WORK / "results.json", DRIVE_OUT / "results.json")
    step(f"Small result files copied to {DRIVE_OUT}")
print(f"\n{sum(ok for _, ok in CHECKS)} of {len(CHECKS)} checks passed")
step("Done")
