"""
Optimasi kecepatan JIT DETERMINISTIK untuk kapal kontainer -- Pelabuhan Hong Kong (Opsi A).
Target waktu = waktu sandar aktual di berth (dari hk_calls_matched.csv); titik keputusan = snapshot ETA (hk_og_eta_snapshots.csv).
Keluaran: hasil_deterministik.json + fig_det_*.png.  Jalankan: python model_jit_deterministik.py
"""
import json, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})
V = np.arange(12, 18.0001, 0.05); OUT = {}
BASE = dict(kappa=0.2, cw=100, cla=1000, c0=10000, delta=2.0, vref=15.0)
HK = (22.32, 114.12)
PORTS = {  # koordinat PERKIRAAN (derajat) -- dipakai hanya untuk uji kewajaran jarak
 "SHEKOU": (22.47, 113.91), "YANTIAN": (22.57, 114.28), "NANSHA": (22.75, 113.62), "NINGBO": (29.93, 121.85), "SHANGHAI": (30.9, 121.9),
 "KAOHSIUNG": (22.57, 120.27), "HAIPHONG": (20.86, 106.79), "HAI PHONG": (20.86, 106.79), "XIAMEN": (24.45, 118.08), "FUJIAN": (25.5, 119.0),
 "LAEM CHABANG": (13.08, 100.88), "HO CHI MINH": (10.76, 106.77), "SINGAPORE": (1.27, 103.82), "BUSAN": (35.1, 129.04), "QINGDAO": (36.07, 120.32),
 "PORT KLANG": (3.0, 101.38), "MANILA": (14.6, 120.95), "KEELUNG": (25.15, 121.74), "TAICHUNG": (24.28, 120.5)}

def ptime(s):
    for f in ("%d-%b-%Y %H:%M", "%d/%m/%Y %H:%M", "%Y/%m/%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try: return pd.to_datetime(s, format=f)
        except Exception: pass
    return pd.NaT
def gc_nm(a, b):
    la1, lo1, la2, lo2 = map(np.radians, (*a, *b)); h = np.sin((la2-la1)/2)**2 + np.cos(la1)*np.cos(la2)*np.sin((lo2-lo1)/2)**2
    return 2 * 3440.065 * np.arcsin(np.sqrt(h))
def port_dist(lp):
    s = str(lp).upper()
    for k, c in PORTS.items():
        if k in s: return gc_nm(c, HK)
    return np.nan

# ---------------- Kasus: titik keputusan per panggilan kontainer ----------------
def make_cases(H=24, tol=6):
    A = pd.read_csv("hk_calls_matched.csv", parse_dates=["t_arr"])
    A = A[A.is_cont & A.is_berth].drop_duplicates(["cs", "t_arr"])[["cs", "t_arr", "loc"]]
    E = pd.read_csv("hk_og_eta_snapshots.csv")
    ccs = next(c for c in E.columns if "call" in c); cet = next(c for c in E.columns if c == "eta" or "eta" in c)
    E = E.assign(cs=E[ccs].str.upper(), t_eta=E[cet].map(ptime), t_snap=pd.to_datetime(E["_snap"], format="%Y%m%d-%H%M", errors="coerce")).dropna(subset=["t_eta", "t_snap"])
    M = A.merge(E[["cs", "t_eta", "t_snap", "last_port"]], on="cs")
    M["lead"] = (M.t_arr - M.t_snap).dt.total_seconds() / 3600
    M = M[(abs(M.lead - H) <= tol) & (abs((M.t_eta - M.t_arr).dt.total_seconds()) <= 48 * 3600)]
    M = M.assign(d=abs(M.lead - H)).sort_values("d").drop_duplicates(["cs", "t_arr"]).sort_values("t_arr").reset_index(drop=True)
    M["e"] = (M.t_eta - M.t_snap).dt.total_seconds() / 3600; M["y"] = M.lead
    M["err"] = M.y - M.e                                    # + : berth/sandar lebih lambat dari ETA
    return M[(M.e >= 1) & (M.y >= 1)].reset_index(drop=True)

# ---------------- Model biaya (deterministik, y diketahui) ----------------
def parts(v, D, y, q):
    T = D / v
    return dict(fuel=q["kappa"]*D*v**2, wait=q["cw"]*np.maximum(y-T, 0), late=q["cla"]*np.maximum(T-y, 0), dis=q["c0"]*((T-y) > q["delta"]))
def tot(v, D, y, q): p = parts(v, D, y, q); return p["fuel"]+p["wait"]+p["late"]+p["dis"]
def best_v(D, yt, q, grid=V):
    """argmin_v C(v; yt). D:(n,), yt:(n,) atau (n,R). Pencarian grid."""
    D = np.asarray(D, float); yt = np.asarray(yt, float); sq = (yt.ndim == 1)
    if sq: yt = yt[:, None]
    C = tot(grid[None, None, :], D[:, None, None], yt[:, :, None], q)
    v = grid[np.argmin(C, axis=2)]; return v[:, 0] if sq else v
def dist_D(M, q, cap=False):
    D = q["vref"] * M.e.values
    if cap:
        dl = M.last_port.map(port_dist).values; D = np.where(np.isnan(dl), D, np.minimum(D, dl))
    return D
def boot(a, b, B=3000, seed=7):
    idx = np.random.default_rng(seed).integers(0, len(a), (B, len(a))); r = 100*(1 - a[idx].mean(1)/b[idx].mean(1))
    return [float(x) for x in np.percentile(r, [2.5, 97.5])]

def evaluate(M, q, cap=False, R=100, sig=(0,), seed=11):
    D = dist_D(M, q, cap); y = M.y.values; e = M.e.values; n = len(M)
    loo = np.array([np.median(np.delete(M.err.values, i)) for i in range(n)])      # koreksi bias leave-one-out
    res = {}
    v = {"RETD": best_v(D, e, q), "SFTW18": np.full(n, 18.0), "JIT": best_v(D, y, q), "ETA+bias": best_v(D, np.maximum(e + loo, 0.5), q)}
    for k, vv in v.items(): res[k] = dict(v=vv, **{p: x for p, x in parts(vv, D, y, q).items()}, total=tot(vv, D, y, q))
    rng = np.random.default_rng(seed)
    for s in sig:
        eps = rng.normal(0, s, (n, R)); vv = best_v(D, np.maximum(y[:, None] + eps, 0.5), q)
        c = tot(vv, D[:, None], y[:, None], q); res[f"JIT_s{s}"] = dict(total=c.mean(1), v=vv.mean(1))
    return res, D

# ================= HASIL UTAMA =================
M = make_cases(24); OUT["kasus"] = dict(n=len(M), H=24, periode=[str(M.t_arr.min()), str(M.t_arr.max())], kapal=int(M.cs.nunique()), berth=int(M["loc"].nunique()),
    err_median=float(M.err.median()), err_mean=float(M.err.mean()), err_sd=float(M.err.std()), err_mae=float(M.err.abs().mean()), err_p10=float(M.err.quantile(.1)), err_p90=float(M.err.quantile(.9)),
    e_median=float(M.e.median()), y_median=float(M.y.median()), share_eta_awal=float((M.e < M.y).mean()))
for H in (12, 48):
    Mh = make_cases(H); OUT[f"kasus_H{H}"] = dict(n=len(Mh), err_median=float(Mh.err.median()), err_mae=float(Mh.err.abs().mean()), err_sd=float(Mh.err.std()))
SIG = [0, 0.5, 1, 2, 3, 4, 6, 8]
res, D = evaluate(M, BASE, sig=SIG)
base_tot = res["RETD"]["total"]
OUT["utama"] = {k: dict(atc=float(r["total"].mean()), v=float(np.mean(r["v"])), save=float(100*(1-r["total"].mean()/base_tot.mean())), ci=boot(r["total"], base_tot))
                for k, r in res.items() if not k.startswith("JIT_s")}
OUT["dekomposisi"] = {k: {p: float(res[k][p].mean()) for p in ("fuel", "wait", "late", "dis")} for k in ("RETD", "SFTW18", "JIT", "ETA+bias")}
OUT["frek"] = {k: dict(telat_gt_delta=float(((D / res[k]["v"]) - M.y.values > BASE["delta"]).mean()), tunggu_jam=float(res[k]["wait"].mean() / BASE["cw"]), telat_jam=float(res[k]["late"].mean() / BASE["cla"])) for k in ("RETD", "SFTW18", "JIT", "ETA+bias")}
OUT["sigma"] = {str(s): dict(atc=float(res[f"JIT_s{s}"]["total"].mean()), save=float(100*(1-res[f"JIT_s{s}"]["total"].mean()/base_tot.mean())), ci=boot(res[f"JIT_s{s}"]["total"], base_tot)) for s in SIG}
cs_ = np.array([OUT["sigma"][str(s)]["atc"] for s in SIG]); tgt = base_tot.mean(); be = None
for i in range(len(SIG)-1):
    if cs_[i] <= tgt < cs_[i+1]: be = float(SIG[i] + (tgt-cs_[i])/(cs_[i+1]-cs_[i])*(SIG[i+1]-SIG[i]))
OUT["break_even_sigma"] = be; OUT["sd_eta_err"] = OUT["kasus"]["err_sd"]
# gambar: nilai informasi
fig, ax = plt.subplots(figsize=(6.2, 3.7)); ax.plot(SIG, cs_, "o-", color="#c33", label="JIT, target dengan galat σ")
ax.axhline(tgt, color="#555", ls="--", label="Ikuti ETA (RETD)"); ax.axhline(res["SFTW18"]["total"].mean(), color="#e90", ls=":", label="Tancap gas 18 kn lalu tunggu")
ax.axhline(res["JIT"]["total"].mean(), color="#27a", ls="-.", label="JIT, target sempurna (σ = 0)")
ax.set_xlabel("Galat informasi target waktu, σ (jam)"); ax.set_ylabel("Biaya rata-rata (USD)"); ax.legend(frameon=False, fontsize=8); ax.set_title("Manfaat JIT menurun dengan galat informasi"); plt.tight_layout(); plt.savefig("fig_det_info.png"); plt.close()
# gambar: penghematan dengan CI
names = ["SFTW18", "ETA+bias", "JIT_s3", "JIT_s2", "JIT"]; lab = ["Tancap gas 18 kn", "ETA terkoreksi bias", "JIT (σ = 3 jam)", "JIT (σ = 2 jam)", "JIT (target sempurna)"]
fig, ax = plt.subplots(figsize=(6.2, 3.3)); yy = np.arange(len(names))[::-1]
for y_, nm, lb in zip(yy, names, lab):
    if nm.startswith("JIT_s"): sv, c_ = OUT["sigma"][nm[5:]]["save"], OUT["sigma"][nm[5:]]["ci"]
    else: sv, c_ = OUT["utama"][nm]["save"], OUT["utama"][nm]["ci"]
    ax.plot(c_, [y_, y_], "-", color="#35597a", lw=2); ax.plot(sv, y_, "o", color="#c33" if "JIT" in lb else "#35597a")
ax.axvline(0, color="gray", ls="--", lw=.9); ax.set_yticks(yy); ax.set_yticklabels(lab); ax.set_xlabel("Penghematan biaya vs ikuti ETA (%)  (kanan = lebih murah)")
ax.set_title(f"Perbandingan kebijakan (n = {len(M)}; titik = rata-rata, garis = CI 95%)", fontsize=9.5); plt.tight_layout(); plt.savefig("fig_det_save.png"); plt.close()
# gambar: dekomposisi
fig, ax = plt.subplots(figsize=(6.2, 3.4)); ks = ["RETD", "SFTW18", "ETA+bias", "JIT"]; lbs = ["Ikuti ETA", "18 kn lalu tunggu", "ETA+koreksi bias", "JIT (target sempurna)"]; bt = np.zeros(4)
for p, c_, l_ in [("fuel", "#9bb", "BBM"), ("wait", "#fc6", "Menunggu"), ("late", "#e77", "Terlambat"), ("dis", "#a55", "Disrupsi")]:
    vals = np.array([OUT["dekomposisi"][k][p] for k in ks]); ax.bar(lbs, vals, bottom=bt, color=c_, label=l_); bt += vals
ax.set_ylabel("Biaya rata-rata (USD)"); ax.legend(frameon=False, fontsize=8, ncol=4, loc="upper center"); ax.set_ylim(0, bt.max()*1.18); plt.setp(ax.get_xticklabels(), fontsize=8); plt.tight_layout(); plt.savefig("fig_det_decomp.png"); plt.close()

# ================= VERIFIKASI =================
ver = {}
rng = np.random.default_rng(3); Dt = rng.uniform(50, 800, 2000); yt = rng.uniform(4, 60, 2000); q0 = {**BASE, "c0": 0.0}
vg = best_v(Dt, yt, q0); vL = (q0["cla"]/(2*q0["kappa"]))**(1/3); va = np.clip(np.minimum(Dt/yt, vL), 12, 18)
ver["analitik"] = dict(n=2000, maks_selisih=float(np.max(np.abs(vg-va))), v_L=float(vL), share_dalam_grid=float(np.mean(np.abs(vg-va) <= 0.0501)))
ver["batas"] = dict(y_sangat_besar=float(best_v(np.array([300.]), np.array([1e4]), q0)[0]), cla_besar_y_kecil=float(best_v(np.array([300.]), np.array([5.]), {**q0, "cla": 1e7})[0]),
    kappa_nol_tepat_waktu=float(best_v(np.array([300.]), np.array([20.]), {**q0, "kappa": 0.0})[0]), cw_besar_y_besar=float(best_v(np.array([300.]), np.array([60.]), {**q0, "cw": 1e7})[0]))
vf = best_v(Dt[:300], yt[:300], q0, grid=np.arange(12, 18.0001, 0.01)); ver["grid"] = dict(maks_selisih_v=float(np.max(np.abs(vf-vg[:300]))), maks_selisih_biaya_rel=float(np.max(np.abs(tot(vf, Dt[:300], yt[:300], q0)-tot(vg[:300], Dt[:300], yt[:300], q0))/tot(vf, Dt[:300], yt[:300], q0))))
ver["monoton_kappa"] = {str(k): float(best_v(np.array([300.]), np.array([20.]), {**q0, "kappa": k})[0]) for k in (0.05, 0.1, 0.2, 0.4, 0.8)}
ver["monoton_cla"] = {str(k): float(best_v(np.array([300.]), np.array([18.]), {**q0, "cla": k})[0]) for k in (200, 500, 1000, 2000, 5000)}
OUT["verifikasi"] = ver

# ================= VALIDASI: kewajaran jarak D =================
dl = M.last_port.map(port_dist).values; known = ~np.isnan(dl); Dv = BASE["vref"]*M.e.values
OUT["validasi_D"] = dict(n_known=int(known.sum()), share_known=float(known.mean()), share_D_melebihi_jarak=float((Dv[known] > 1.1*dl[known]).mean()) if known.any() else None,
    rasio_median=float(np.median(Dv[known]/dl[known])) if known.any() else None)
OUT["validasi_err_antar_H"] = {"24": OUT["kasus"]["err_mae"], "12": OUT["kasus_H12"]["err_mae"], "48": OUT["kasus_H48"]["err_mae"]}

# ================= SENSITIVITAS =================
rows = []
def addrow(name, val, q, cap=False):
    r, _ = evaluate(M, q, cap=cap, R=60, sig=(2,)); b = r["RETD"]["total"]
    rows.append(dict(parameter=name, nilai=val, RETD=float(b.mean()), JIT=float(r["JIT"]["total"].mean()), save_JIT=float(100*(1-r["JIT"]["total"].mean()/b.mean())), ci_JIT=boot(r["JIT"]["total"], b),
                     save_s2=float(100*(1-r["JIT_s2"]["total"].mean()/b.mean())), ci_s2=boot(r["JIT_s2"]["total"], b), save_bias=float(100*(1-r["ETA+bias"]["total"].mean()/b.mean())), ci_bias=boot(r["ETA+bias"]["total"], b)))
for nm, vals in [("c0", [0, 10000, 20000]), ("kappa", [0.1, 0.2, 0.4]), ("cla", [500, 1000, 2000]), ("cw", [50, 100, 200]), ("delta", [1, 2, 3, 6]), ("vref", [13, 15, 17])]:
    for v_ in vals: addrow(nm, v_, {**BASE, nm: v_})
addrow("D_dibatasi_jarak", "ya", BASE, cap=True)
OUT["sensitivitas"] = rows; pd.DataFrame(rows).to_csv("sensitivitas_deterministik.csv", index=False)

# ================= ANALISIS ERROR: bias pada target =================
bias = {}; D0 = dist_D(M, BASE)
for b_ in [-6, -4, -2, -1, 0, 1, 2, 4, 6]:
    v_ = best_v(D0, np.maximum(M.y.values + b_, 0.5), BASE); bias[str(b_)] = float(tot(v_, D0, M.y.values, BASE).mean())
OUT["bias_target"] = bias
fig, ax = plt.subplots(figsize=(5.4, 3.4)); xs = [float(k) for k in bias]; ax.plot(xs, list(bias.values()), "s-", color="#27a", label="JIT dengan target bergeser")
ax.axhline(tgt, color="#555", ls="--", label="Ikuti ETA (RETD)"); ax.set_xlabel("Bias target (jam; + = target lebih lambat dari sandar aktual)"); ax.set_ylabel("Biaya rata-rata (USD)"); ax.legend(frameon=False, fontsize=8); plt.tight_layout(); plt.savefig("fig_det_bias.png"); plt.close()
# derau Monte Carlo pada kurva sigma (benih berbeda)
mc = [evaluate(M, BASE, R=100, sig=(2,), seed=s)[0]["JIT_s2"]["total"].mean() for s in range(100, 108)]
OUT["derau_MC"] = dict(rata=float(np.mean(mc)), sd=float(np.std(mc, ddof=1)))
json.dump(OUT, open("hasil_deterministik.json", "w"), indent=1, ensure_ascii=False); print("selesai")
