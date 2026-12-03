"""
Cek kelayakan topik: apakah data Marine Department HK cukup untuk merekonstruksi ketersediaan berth?
  python cek_okupansi_berth_hk.py          -> unduh (bila belum ada), pasangkan kedatangan-keberangkatan, bangun okupansi per berth
Hasil: hk_calls_matched.csv, hk_berth_availability.csv + ringkasan kelayakan di layar.
Opsional: hk_og_eta_snapshots.csv (dari tarik_data_hongkong.py) di folder yang sama -> cek ketersediaan ETA & last_port.
Sumber: Marine Department HKSAR via DATA.GOV.HK (data dari nakhoda/operator; tanpa jaminan akurasi dari MD).
"""
import os, time, requests, pandas as pd, xml.etree.ElementTree as ET

API = "https://app.data.gov.hk/v1/historical-archive"
BASE = "https://www.mardep.gov.hk/e_files/en/opendata/"
ARR_CODE, DEP_CODES = "RP05005i", ["RP05505i"]     # arrived / departed in last 36 hours (kode DEP: cek hasil di layar)
DAYS = 30                                           # naikkan ke 60-90 bila arsip tersedia
STEP = 36                                           # 36 x 20 menit = ~12 jam; jendela daftar 36 jam -> tidak ada yang terlewat
END = pd.Timestamp.today().normalize() - pd.Timedelta(days=1)
START = END - pd.Timedelta(days=DAYS - 1)
f8 = lambda t: t.strftime("%Y%m%d")

def jget(path, **p):
    r = requests.get(f"{API}/{path}", params=p, timeout=60); r.raise_for_status(); return r.json()

def stamps(url):
    ts, s = [], START
    while s <= END:                                   # potong per 14 hari agar aman
        e = min(s + pd.Timedelta(days=13), END)
        js = jget("list-file-versions", url=url, start=f8(s), end=f8(e))
        ts += js.get("timestamps") or next((v for v in js.values() if isinstance(v, list)), [])
        s = e + pd.Timedelta(days=1)
    return sorted(set(ts))

def records(b):
    out = []
    for el in ET.fromstring(b).iter():
        kids = list(el)
        if kids and all(len(k) == 0 for k in kids):
            out.append({k.tag.strip().lower(): (k.text or "").strip() for k in kids})
    return out

def collect(code, label):
    path = f"hk_{label}_{DAYS}d.csv"
    if os.path.exists(path):
        print(f"  {label}: pakai cache {path}"); return pd.read_csv(path)
    url = BASE + code + ".XML"; ts = stamps(url); print(f"  {code}: {len(ts)} versi arsip, ambil tiap {STEP}")
    rows = []
    for t in ts[::STEP]:
        r = requests.get(f"{API}/get-file", params={"url": url, "time": t}, timeout=60)
        if r.status_code == 200:
            try:
                for rec in records(r.content): rec["_snap"] = t; rows.append(rec)
            except ET.ParseError: pass
        time.sleep(0.1)
    df = pd.DataFrame(rows); df.to_csv(path, index=False); return df

def ptime(s):
    for f in ("%d-%b-%Y %H:%M", "%d/%m/%Y %H:%M", "%Y/%m/%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try: return pd.to_datetime(s, format=f)
        except Exception: pass
    return pd.NaT

def col(df, *alts):
    for kws in alts:
        for c in df.columns:
            if all(k in c for k in kws): return c
    raise KeyError(f"kolom {alts} tidak ditemukan. Kolom tersedia: {list(df.columns)}")

def analyze(arr, dep, eta=None):
    # ---- 1. Normalisasi ----
    ca, ta, la = col(arr, ("call",)), col(arr, ("arrival",), ("time",)), col(arr, ("location",))
    cd, td = col(dep, ("call",)), col(dep, ("depart", "time"), ("depart",), ("time",))
    ld = next((c for c in dep.columns if "location" in c or "berth" in c), None)
    A = arr.assign(cs=arr[ca].str.upper(), t_arr=arr[ta].map(ptime), loc=arr[la].str.upper().str.strip(), typ=arr.get("ship_type", "").astype(str).str.upper())
    A = A.drop_duplicates(["cs", "t_arr", "loc"]).dropna(subset=["t_arr"])
    D = dep.assign(cs=dep[cd].str.upper(), t_dep=dep[td].map(ptime), loc_dep=(dep[ld].str.upper().str.strip() if ld else None))
    D = D.drop_duplicates(["cs", "t_dep"]).dropna(subset=["t_dep"])
    print(f"\nKedatangan unik: {len(A)} | keberangkatan unik: {len(D)} | kolom keberangkatan: {list(dep.columns)}")
    print("Contoh keberangkatan:", D.iloc[0][[c for c in D.columns if c in (cd, td, ld, 'cs', 't_dep', 'loc_dep')]].to_dict() if len(D) else "-")

    # ---- 2. Pasangkan: keberangkatan pertama setelah kedatangan (<= 14 hari), kapal yang sama ----
    m = A.merge(D[["cs", "t_dep", "loc_dep"]], on="cs", how="left")
    m = m[(m.t_dep >= m.t_arr - pd.Timedelta(hours=1)) & (m.t_dep - m.t_arr <= pd.Timedelta(days=14))]
    m = m.sort_values("t_dep").drop_duplicates(["cs", "t_arr", "loc"])
    A = A.merge(m[["cs", "t_arr", "loc", "t_dep", "loc_dep"]], on=["cs", "t_arr", "loc"], how="left")
    A["is_berth"] = A["loc"].str.contains("BERTH|TERMINAL", regex=True)
    A["is_cont"] = A["typ"].str.contains("CONTAIN")
    A["stay_h"] = (A.t_dep - A.t_arr).dt.total_seconds() / 3600
    print(f"\nTingkat pemasangan kedatangan->keberangkatan: semua {A.t_dep.notna().mean():.0%} | kontainer di berth "
          f"{A[A.is_cont & A.is_berth].t_dep.notna().mean():.0%} (n={int((A.is_cont & A.is_berth).sum())})")
    if ld:
        both = A[A.t_dep.notna() & A.loc_dep.notna()]
        print(f"Lokasi keberangkatan = lokasi kedatangan: {(both['loc'] == both.loc_dep).mean():.0%} dari {len(both)} pasangan")
    print("Lama tambat kontainer di berth (jam):\n", A[A.is_cont & A.is_berth].stay_h.describe().round(1).to_string())
    A.to_csv("hk_calls_matched.csv", index=False)

    # ---- 3. Ketersediaan berth: keberangkatan penghuni sebelumnya di berth yang sama ----
    B = A[A.is_cont & A.is_berth].sort_values(["loc", "t_arr"]).copy()
    allB = A[A.is_berth].sort_values(["loc", "t_arr"]).copy()           # penghuni sebelumnya boleh kapal apa pun
    rows = []
    for _, r in B.iterrows():
        prev = allB[(allB["loc"] == r["loc"]) & (allB.t_arr < r.t_arr) & allB.t_dep.notna()]
        if len(prev):
            p = prev.iloc[-1]; rows.append(dict(cs=r.cs, berth=r["loc"], t_arr=r.t_arr, prev_cs=p.cs, prev_dep=p.t_dep,
                                                 gap_h=(r.t_arr - p.t_dep).total_seconds() / 3600))
    V = pd.DataFrame(rows); V.to_csv("hk_berth_availability.csv", index=False)
    print(f"\nPanggilan kontainer di berth: {len(B)} | punya penghuni sebelumnya yang teramati: {len(V)}")
    if len(V):
        neg = (V.gap_h < 0).mean(); big = (V.gap_h > 72).mean(); ok = V[(V.gap_h >= 0) & (V.gap_h <= 72)]
        print(f"gap (tiba - keberangkatan penghuni sebelumnya), jam:\n{V.gap_h.describe().round(1).to_string()}")
        print(f"gap < 0 (tumpang tindih/ketidakkonsistenan data): {neg:.0%} | gap > 72 jam (berth lama kosong): {big:.0%}")
        print(f"Kasus valid (0 <= gap <= 72 jam): {len(ok)}")
    # ---- 4. Waktu tunggu teramati: anchorage -> berth pada kapal yang sama ----
    anch = A[A["loc"].str.contains("ANCHORAGE|BUOY", regex=True) & A.is_cont]
    seq = anch.merge(B[["cs", "t_arr", "loc"]], on="cs", suffixes=("_a", "_b"))
    seq = seq[(seq.t_arr_b > seq.t_arr_a) & (seq.t_arr_b - seq.t_arr_a <= pd.Timedelta(hours=72))]
    w = (seq.t_arr_b - seq.t_arr_a).dt.total_seconds() / 3600
    print(f"\nUrutan anchorage->berth kontainer (<=72 jam): {len(seq)} | tunggu >0,5 jam: {(w > 0.5).sum()}")
    # ---- 5. Ketersediaan ETA (titik keputusan) & last_port ----
    if eta is not None and len(eta):
        e = eta.assign(cs=eta[col(eta, ("call",))].str.upper(), t_eta=eta[col(eta, ("eta",))].map(ptime),
                       t_snap=pd.to_datetime(eta["_snap"], format="%Y%m%d-%H%M", errors="coerce"))
        j = B.merge(e[["cs", "t_snap", "last_port"]], on="cs"); j = j[(j.t_arr - j.t_snap) >= pd.Timedelta(hours=12)]
        print(f"\nPanggilan berth kontainer dengan ETA tercatat >=12 jam sebelum tiba: {j.cs.nunique()} dari {B.cs.nunique()}")
        print("last_port teratas:", j.drop_duplicates('cs').last_port.value_counts().head(8).to_dict())
    # ---- 6. Vonis kelayakan ----
    n_ok = len(V[(V.gap_h >= 0) & (V.gap_h <= 72)]) if len(V) else 0
    print("\n=== VONIS KELAYAKAN ===")
    print(f"Kasus ketersediaan-berth valid: {n_ok} ->", "LAYAK (>=300)" if n_ok >= 300 else "MARGINAL (100-299): perpanjang DAYS" if n_ok >= 100 else "KURANG: perpanjang DAYS dan/atau periksa kolom keberangkatan")

if __name__ == "__main__":
    print(f"Periode {START.date()} s.d. {END.date()}")
    arr = collect(ARR_CODE, "arrivals")
    dep = None
    for c in DEP_CODES:
        try:
            dep = collect(c, "departures")
            if len(dep): break
        except Exception as ex: print(f"  {c} gagal: {ex}")
    if dep is None or dep.empty: raise SystemExit("Daftar keberangkatan tidak terunduh. Kirim output ini ke asisten.")
    eta = pd.read_csv("hk_og_eta_snapshots.csv") if os.path.exists("hk_og_eta_snapshots.csv") else None
    analyze(arr, dep, eta)
