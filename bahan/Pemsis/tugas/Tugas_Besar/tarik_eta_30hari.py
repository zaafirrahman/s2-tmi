"""
Unduh snapshot ETA kapal samudra (Marine Department HK) untuk ~33 hari, supaya model deterministik punya lebih banyak kasus.
Jalankan:  python tarik_eta_30hari.py
Hasil: hk_og_eta_snapshots.csv  (file lama, jika ada, otomatis diganti nama menjadi hk_og_eta_snapshots_14d_lama.csv)
Taruh di folder yang sama dengan hk_calls_matched.csv, lalu kirim hk_og_eta_snapshots.csv yang baru ke asisten.
Butuh: pip install requests pandas
"""
import os, time, requests, pandas as pd, xml.etree.ElementTree as ET

API = "https://app.data.gov.hk/v1/historical-archive"
URL = "https://www.mardep.gov.hk/e_files/en/opendata/RP04005i.XML"      # Vessels due to arrive (ETA)
DAYS, STEP = 33, 6                      # 33 hari (mulai sebelum data kedatangan 3 Nov); ambil tiap 6 snapshot (~2 jam)
END = pd.Timestamp.today().normalize() - pd.Timedelta(days=1)
START = END - pd.Timedelta(days=DAYS - 1)
f8 = lambda t: t.strftime("%Y%m%d")

def jget(path, **p):
    r = requests.get(f"{API}/{path}", params=p, timeout=60); r.raise_for_status(); return r.json()

def stamps():
    ts, s = [], START
    while s <= END:                                   # potong per 14 hari agar aman
        e = min(s + pd.Timedelta(days=13), END)
        js = jget("list-file-versions", url=URL, start=f8(s), end=f8(e))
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

if __name__ == "__main__":
    print(f"Periode {START.date()} s.d. {END.date()}")
    ts = stamps(); sel = ts[::STEP]; print(f"{len(ts)} versi arsip -> mengunduh {len(sel)} snapshot")
    rows = []
    for i, t in enumerate(sel):
        try:
            r = requests.get(f"{API}/get-file", params={"url": URL, "time": t}, timeout=60)
            if r.status_code == 200:
                for rec in records(r.content): rec["_snap"] = t; rows.append(rec)
        except Exception as ex: print("  lewati", t, ex)
        if i % 50 == 0: print(f"  {i}/{len(sel)}")
        time.sleep(0.1)
    df = pd.DataFrame(rows)
    if os.path.exists("hk_og_eta_snapshots.csv"): os.replace("hk_og_eta_snapshots.csv", "hk_og_eta_snapshots_14d_lama.csv")
    df.to_csv("hk_og_eta_snapshots.csv", index=False)
    print(f"Selesai: {len(df)} baris, kolom {list(df.columns)}")
