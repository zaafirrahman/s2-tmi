import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})
def ptime(s):
    for f in ("%d-%b-%Y %H:%M", "%d/%m/%Y %H:%M", "%Y/%m/%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try: return pd.to_datetime(s, format=f)
        except Exception: pass
    return pd.NaT
def cases(H, tol=6):
    A = pd.read_csv("hk_calls_matched.csv", parse_dates=["t_arr"]); A = A[A.is_cont & A.is_berth].drop_duplicates(["cs", "t_arr"])[["cs", "t_arr"]]
    E = pd.read_csv("hk_og_eta_snapshots.csv"); E = E.assign(cs=E.call_sign.str.upper(), t_eta=E.eta.map(ptime), t_snap=pd.to_datetime(E._snap, format="%Y%m%d-%H%M", errors="coerce")).dropna(subset=["t_eta", "t_snap"])
    M = A.merge(E[["cs", "t_eta", "t_snap"]], on="cs"); M["lead"] = (M.t_arr - M.t_snap).dt.total_seconds()/3600
    M = M[(abs(M.lead-H) <= tol) & (abs((M.t_eta-M.t_arr).dt.total_seconds()) <= 48*3600)]
    M = M.assign(d=abs(M.lead-H)).sort_values("d").drop_duplicates(["cs", "t_arr"]); M["e"] = (M.t_eta-M.t_snap).dt.total_seconds()/3600; M["err"] = M.lead-M.e
    return M[(M.e >= 1) & (M.lead >= 1)]
Hs = [12, 24, 48]; data = [cases(h).err.values for h in Hs]
fig, ax = plt.subplots(figsize=(5.6, 3.5)); ax.boxplot(data, tick_labels=[f"≈{h} jam\n(n = {len(d)})" for h, d in zip(Hs, data)], showfliers=False)
ax.axhline(0, color="gray", ls="--", lw=.8); ax.set_ylabel("Galat = waktu sandar aktual − ETA (jam)"); ax.set_xlabel("Horizon: waktu pelaporan ETA sebelum sandar"); ax.set_title("Galat ETA kapal kontainer menurut horizon"); plt.tight_layout(); plt.savefig("fig_det_galat.png"); plt.close()
# overlap per berth
V = pd.read_csv("hk_berth_availability.csv"); g = V.groupby("berth").agg(n=("gap_h", "size"), neg=("gap_h", lambda x: (x < 0).mean())); g = g[g.n >= 15].sort_values("neg", ascending=False)
lab = [b.replace("KWAICHUNG CONTR. ", "").replace("KWAI CHUNG CONTR. ", "").replace("BERTH NO. ", "B").replace("(TERMINAL", "(T").strip() for b in g.index]
fig, ax = plt.subplots(figsize=(6.2, 3.4)); ax.bar(range(len(g)), g.neg*100, color="#35597a"); ax.axhline(10, color="#c33", ls="--", lw=1, label="batas konsistensi 10%")
ax.set_xticks(range(len(g))); ax.set_xticklabels(lab, rotation=70, ha="right", fontsize=7); ax.set_ylabel("Kasus tumpang tindih (%)"); ax.legend(frameon=False, fontsize=8); ax.set_title("Berth tidak eksklusif: tumpang tindih penghuni per berth"); plt.tight_layout(); plt.savefig("fig_overlap.png"); plt.close()
g.to_csv("overlap_per_berth.csv")
# diagram konseptual
fig, ax = plt.subplots(figsize=(10, 4.4)); ax.set_xlim(0, 100); ax.set_ylim(0, 44); ax.axis("off")
def box(x, y, w, h, t, fc="#eef3f8", ec="#35597a", bold=False): ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", fc=fc, ec=ec, lw=1.1)); ax.text(x+w/2, y+h/2, t, ha="center", va="center", fontsize=8.6, fontweight="bold" if bold else "normal", linespacing=1.25)
def arr(a, b, c, d): ax.add_patch(FancyArrowPatch((a, b), (c, d), arrowstyle="-|>", mutation_scale=11, lw=1.1, color="#35597a"))
for x, t in [(1, "1. DATA"), (26, "2. KASUS KEPUTUSAN"), (53, "3. OPTIMASI"), (79, "4. EVALUASI")]: ax.text(x+9.5, 41, t, ha="center", fontsize=10, fontweight="bold", color="#35597a")
box(1, 27, 19, 9, "Snapshot ETA kapal\n(jam tersisa, last_port)", fc="#f4f4f4", ec="#777"); box(1, 14.5, 19, 9, "Kedatangan di berth\n(waktu sandar aktual)", fc="#f4f4f4", ec="#777"); box(1, 2, 19, 9, "Parameter biaya\nBBM, tunggu, telat, disrupsi", fc="#f4f4f4", ec="#777")
box(26, 25, 19, 11, "Titik keputusan ≈24 jam\nsebelum sandar:\nETA e, target aktual y"); box(26, 9, 19, 11, "Jarak sisa\nD = v_ref × e\n(uji: dibatasi jarak last_port)")
box(53, 25, 19, 11, "Biaya C(v; y)\n= BBM + tunggu\n+ telat + disrupsi"); box(53, 9, 19, 11, "Cari v* di [12, 18] kn\n(grid 0,05 kn; verifikasi\nterhadap solusi analitis)")
box(79, 25, 20, 11, "Kebijakan: ikuti ETA, 18 kn,\nETA+bias, JIT (target\nbergalat σ)", fc="#fdecea", ec="#c33", bold=True); box(79, 6, 20, 14, "Replay terhadap realisasi:\nbiaya, regret, CI bootstrap;\nbreak-even galat σ*", fc="#eaf5ea", ec="#3a8a3a")
arr(20.5, 31.5, 25.5, 31.5); arr(20.5, 19, 25.5, 28); arr(35.5, 24.5, 35.5, 20.5); arr(45.5, 14.5, 52.5, 27); arr(62.5, 24.5, 62.5, 20.5); arr(72.5, 14.5, 78.5, 28); arr(89, 24.5, 89, 20.5); arr(20.5, 6.5, 52.5, 12)
ax.text(50, 0.3, "Gambar 1. Model konseptual optimasi kecepatan JIT deterministik untuk kapal kontainer", ha="center", fontsize=8.5, style="italic")
plt.tight_layout(); plt.savefig("fig_det_konseptual.png", dpi=170, bbox_inches="tight")
print(g.round(2).head(6))
