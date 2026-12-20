"""
analisis_logit.py  --  Analisis Tugas Besar TI5002
Daya prediksi sinyal radar (Mom14, Vol_Surge, Range_Pos, Trigger) terhadap arah return 5 hari.

Masukan : dataset_out/panel_raw.csv (hasil build_dataset.py) atau panel_raw.csv di folder yang sama
Keluaran: sample.pkl, decile_*.csv, oos_results.csv, gambar1..3 (png); tabel dicetak ke layar
Jalankan: python analisis_logit.py        (butuh pandas, numpy, scipy, statsmodels, scikit-learn, matplotlib)

Urutan: [0] siapkan sampel -> [1] logit utama & diagnostik -> [2] model tambahan (jendela, pasar,
        DV alternatif, kelompok harga) -> [3] two-way cluster, FE dua arah, desil, walk-forward -> [4] gambar
        -> [5] asumsi OLS, sensitivitas penyaringan, Mom14^2 -> [6] walk-forward linear vs kuadrat
Catatan: versi bernarasi dan lengkap dengan gambar ada di analisis_tugas_besar.ipynb
"""
import pandas as pd, numpy as np, warnings
warnings.filterwarnings("ignore")
ETF = """ACP BLOK ARKK XLY XLP SOXS SOXL TSLL DIA XLE XLF SKYY CIBR TEM QYLD BOTZ CONL NVDL XLV DBA UUP QQQM PDBC PGX SPHD SPLV SGOV SHY TLT IEF IBIT FXI AOR HDV ICLN HYG LQD IGOV EMB MBB ACWI EWZ MCHI EIDO EWY IWM SOXX SLV JPIN JEPQ KWEB XLB FNGU QQQ BITO TQQQ SQQQ SPY SCHD GLD XBI XLK MSTU USO XLU GDX SMH VIG VWO VNQI VYM VGT VCIT VNQ VCSH VTIP VEA BND BNDX VXUS VTI VTV""".split()
EXCL = ETF + ["TEF.MC"]
WARMUP = 20      # hari bursa awal yang dibuang
MINPRICE = 5.0
CONT = ["Mom14", "Vol_Surge", "Range_Pos", "ln_Price"]

def load(warmup=WARMUP, minprice=MINPRICE, excl=True, winsor=True):
    import os
    path = "dataset_out/panel_raw.csv" if os.path.exists("dataset_out/panel_raw.csv") else "panel_raw.csv"
    p = pd.read_csv(path, parse_dates=["Date"])
    n0 = len(p)
    p = p[p.Hari_Bursa == 1].sort_values(["Ticker", "Date"]).copy()
    cal = sorted(p.Date.unique()); ci = {d: i for i, d in enumerate(cal)}
    p["ci"] = p.Date.map(ci)
    # umur sinyal dihitung SEBELUM penyaringan (butuh riwayat penuh)
    p["trig"] = (p["Distance_%"] > 0)
    lt = p.ci.where(p.trig); p["umur"] = p.ci - lt.groupby(p.Ticker).ffill()
    log = {"baris_master": n0, "hari_bursa": len(p)}
    p = p[p.Up5.notna()]; log["punya_Up5"] = len(p)
    if excl: p = p[~p.Ticker.isin(EXCL)]
    log["buang_ETF_TEF"] = len(p)
    p = p[p.Price >= minprice]; log["harga>=min"] = len(p)
    p = p[p.ci >= warmup]; log["setelah_warmup"] = len(p)
    p = p.dropna(subset=["Mom14", "Vol_Surge", "Range_Pos", "ln_Price", "Trigger", "Ret5", "Up5"]).copy()
    log["tanpa_NaN"] = len(p)
    p["Ret5_raw"] = p.Ret5
    if winsor:
        for c in ["Mom5", "Mom10", "Mom14", "Mom21", "Ret5"]:
            lo, hi = p[c].quantile([.01, .99]); p[c] = p[c].clip(lo, hi)
    p["Up5"] = (p.Ret5_raw > 0).astype(int)          # return nol -> 0 (tidak naik)
    p["Trigger"] = p.Trigger.astype(int)
    p["lnUmur"] = np.log1p(p.umur.fillna(p.umur.max()))
    return p.reset_index(drop=True), log

def design(p, cols, datefe=True):
    X = p[cols].astype(float).copy()
    if datefe:
        D = pd.get_dummies(p.Date, prefix="d", drop_first=True).astype(float)
        X = pd.concat([X, D], axis=1)
    X.insert(0, "const", 1.0)
    return X

print("\n" + "="*20 + " [0] SIAPKAN SAMPEL " + "="*20)
_p, _log = load(); print(_log)
print("ticker:", _p.Ticker.nunique(), "| tanggal:", _p.Date.nunique(), _p.Date.min().date(), "->", _p.Date.max().date())
_p.to_pickle("sample.pkl")

print("\n" + "="*20 + " [1] m1.py " + "="*20)
import time, pickle
import statsmodels.api as sm
from sklearn.metrics import roc_auc_score
p=pd.read_pickle('sample.pkl')
g=pd.factorize(p.Ticker)[0]
base=["Mom14","Vol_Surge","Range_Pos","Trigger","ln_Price"]
t=time.time()
# model nol: hanya efek tanggal
X0=design(p,[],True); m0=sm.Logit(p.Up5,X0).fit(disp=0,maxiter=100)
X1=design(p,base,True); m1=sm.Logit(p.Up5,X1).fit(disp=0,maxiter=100,cov_type='cluster',cov_kwds={'groups':g})
print('waktu',round(time.time()-t,1),'s | konvergen:',m1.mle_retvals['converged'])
tab=pd.DataFrame({'coef':m1.params,'se_cl':m1.bse,'z':m1.tvalues,'p':m1.pvalues,'OR':np.exp(m1.params)}).loc[['const']+base]
sd=p[CONT].std()
tab['OR_per_1SD']=[np.nan]+[np.exp(m1.params[c]*sd[c]) if c in sd else np.nan for c in base]
print(tab.round(4).to_string())
lr=2*(m1.llf-m0.llf); print('LR (5 prediktor vs hanya date FE): chi2=%.2f df=5 p=%.4f'%(lr, __import__('scipy').stats.chi2.sf(lr,5)))
print('McFadden R2 vs null (tanpa FE):', round(1-m1.llf/sm.Logit(p.Up5,np.ones(len(p))).fit(disp=0).llf,4),' | vs date-FE-only:',round(1-m1.llf/m0.llf,5))
ph=m1.predict(X1); print('AUC in-sample (dengan date FE):',round(roc_auc_score(p.Up5,ph),4))
# AUC tanpa efek tanggal: hanya dari prediktor (linear index tanpa dummy)
z=X1[['const']+base]@m1.params[['const']+base]; print('AUC dari 5 prediktor saja:',round(roc_auc_score(p.Up5,z),4))
# Hosmer-Lemeshow 10 desil
dfh=pd.DataFrame({'y':p.Up5,'ph':ph}); dfh['b']=pd.qcut(dfh.ph,10,duplicates='drop')
gg=dfh.groupby('b',observed=True).agg(n=('y','size'),o=('y','sum'),e=('ph','sum'))
hl=(((gg.o-gg.e)**2)/(gg.e*(1-gg.e/gg.n))).sum(); print('Hosmer-Lemeshow chi2=%.2f df=%d p=%.4f'%(hl,len(gg)-2,__import__('scipy').stats.chi2.sf(hl,len(gg)-2)))
print('Akurasi (cutoff 0.5): %.4f | baseline kelas mayoritas: %.4f'%(((ph>.5)==p.Up5).mean(), max(p.Up5.mean(),1-p.Up5.mean())))
# linearitas: tambah kuadrat
q=p.copy()
for c in CONT: q[c+'_2']=q[c]**2
Xq=design(q,base+[c+'_2' for c in CONT],True); mq=sm.Logit(q.Up5,Xq).fit(disp=0,maxiter=100)
lrq=2*(mq.llf-m1.llf); print('Uji linearitas (kuadrat 4 var kontinu): chi2=%.2f df=4 p=%.4f'%(lrq,__import__('scipy').stats.chi2.sf(lrq,4)))
pickle.dump({'tab':tab,'llf':m1.llf,'llf0':m0.llf,'n':len(p)},open('m1.pkl','wb'))


print("\n" + "="*20 + " [2] m2.py " + "="*20)
import pickle, time
import statsmodels.api as sm
from sklearn.metrics import roc_auc_score
from scipy import stats
p=pd.read_pickle('sample.pkl')
def fit(p,cols,y='Up5',fe=True,kind='logit'):
    g=pd.factorize(p.Ticker)[0]; X=design(p,cols,fe)
    mod=sm.Logit(p[y],X) if kind=='logit' else sm.OLS(p[y],X)
    kw=dict(disp=0,maxiter=100) if kind=='logit' else {}
    return mod.fit(cov_type='cluster',cov_kwds={'groups':g},**kw), X
def row(m,cols,label):
    return {'model':label, **{f'{c}': f"{m.params[c]:+.4f} (p={m.pvalues[c]:.3f})" for c in cols}}
base=["Mom14","Vol_Surge","Range_Pos","Trigger","ln_Price"]
out=[]
# A. Wald gabungan H1-H4 (cluster)
m,X=fit(p,base); names=["Mom14","Vol_Surge","Range_Pos","Trigger"]
R=np.zeros((4,len(m.params))); 
for i,c in enumerate(names): R[i,list(m.params.index).index(c)]=1
w=m.wald_test(R,scalar=True); print('Wald gabungan H1-H4 (cluster): chi2=%.2f df=4 p=%.4f'%(float(w.statistic),float(w.pvalue)))
# B. sensitivitas jendela
print('\n== B. Sensitivitas jendela momentum (logit, date FE) ==')
sdm={}
for wdw in [5,10,14,21]:
    c=f"Mom{wdw}"; cols=[c,"Vol_Surge","Range_Pos","Trigger","ln_Price"]
    m,X=fit(p,cols); sd=p[c].std()
    z=X[['const']+cols]@m.params[['const']+cols]; auc=roc_auc_score(p.Up5,z)
    print(f"{c:6s} beta={m.params[c]:+.5f} p={m.pvalues[c]:.4f} OR/1SD={np.exp(m.params[c]*sd):.4f} | RangePos beta={m.params['Range_Pos']:+.4f} p={m.pvalues['Range_Pos']:.3f} | llf={m.llf:.1f} AUC(prediktor)={auc:.4f}")
# C. spesifikasi alternatif: kontrol pasar, tanpa date FE
print('\n== C. Logit dengan kontrol pasar (tanpa date FE) ==')
mk=["SPY_Ret1","VIX","WTI_Ret1","TNX","dTNX"]
m,X=fit(p,base+mk,fe=False)
print(pd.DataFrame({'coef':m.params,'p':m.pvalues,'OR':np.exp(m.params)}).round(4).to_string())
# D. variabel dependen alternatif
print('\n== D. DV alternatif (date FE) ==')
m,_=fit(p,base,y='Up5_ex'); print('Logit Up5_ex   :',{c:f"{m.params[c]:+.4f} (p={m.pvalues[c]:.3f})" for c in base})
m,_=fit(p,base,y='Ret5',kind='ols'); print('OLS Ret5 (%)   :',{c:f"{m.params[c]:+.4f} (p={m.pvalues[c]:.3f})" for c in base}); print('   R2 total=%.4f'%m.rsquared)
# R2 within: tanpa date FE untuk prediktor saja
m2,_=fit(p,base,y='Ret5',fe=False,kind='ols'); print('   OLS tanpa FE R2=%.5f adjR2=%.5f'%(m2.rsquared,m2.rsquared_adj))
# E. kelompok harga
print('\n== E. Per kelompok harga (logit, date FE) ==')
for lab,(lo,hi) in {'5-20':(5,20),'20-100':(20,100),'>100':(100,1e9)}.items():
    s=p[(p.Price>=lo)&(p.Price<hi)]; m,_=fit(s,base)
    print(f"{lab:7s} n={len(s):6d}",{c:f"{m.params[c]:+.4f}(p={m.pvalues[c]:.2f})" for c in base})
# F. ln(Vol_Surge) & umur sinyal
print('\n== F. Ekstensi ==')
q=p.copy(); q['lnVol']=np.log(q.Vol_Surge.clip(lower=1e-3))
m,_=fit(q,["Mom14","lnVol","Range_Pos","Trigger","ln_Price"]); print('ln(Vol_Surge):',{c:f"{m.params[c]:+.4f}(p={m.pvalues[c]:.3f})" for c in ["Mom14","lnVol","Range_Pos","Trigger","ln_Price"]})
m,_=fit(q,base+["lnUmur"]); print('+ ln(1+umur sinyal):',{c:f"{m.params[c]:+.4f}(p={m.pvalues[c]:.3f})" for c in base+["lnUmur"]})
# G. kuadrat per variabel (sumber nonlinearitas)
print('\n== G. Sumber nonlinearitas (LR tiap kuadrat) ==')
m1,_=fit(p,base,fe=True)
for c in CONT:
    q=p.copy(); q[c+'_2']=q[c]**2; mq,_=fit(q,base+[c+'_2'])
    print(f"{c:10s} kuadrat beta={mq.params[c+'_2']:+.5f} p(cluster)={mq.pvalues[c+'_2']:.4f}")


print("\n" + "="*20 + " [3] m3.py " + "="*20)
import statsmodels.api as sm
from sklearn.metrics import roc_auc_score, log_loss
p=pd.read_pickle('sample.pkl').sort_values(['Date','Ticker']).reset_index(drop=True)
base=["Mom14","Vol_Surge","Range_Pos","Trigger","ln_Price"]; mk=["SPY_Ret1","VIX","WTI_Ret1","TNX","dTNX"]
# ---- 1. spesifikasi tanpa date FE dengan SE two-way cluster (ticker x tanggal)
gt=pd.factorize(p.Ticker)[0]; gd=pd.factorize(p.Date)[0]
X=design(p,base+mk,False); m=sm.Logit(p.Up5,X).fit(disp=0,maxiter=100,cov_type='cluster',cov_kwds={'groups':np.column_stack([gt,gd])})
print('== Logit kontrol pasar, SE two-way cluster (ticker, tanggal) ==')
print(pd.DataFrame({'coef':m.params,'se':m.bse,'p':m.pvalues,'OR':np.exp(m.params)}).round(4).to_string())
# ---- 2. LPM dengan ticker FE + date FE (demeaning bergantian), SE cluster ticker
Z=p[['Up5']+base].astype(float).copy()
for _ in range(15):
    Z=Z-Z.groupby(p.Ticker).transform('mean'); Z=Z-Z.groupby(p.Date).transform('mean')
mf=sm.OLS(Z['Up5'],Z[base]).fit(cov_type='cluster',cov_kwds={'groups':gt})
print('\n== LPM two-way FE (ticker + tanggal), SE cluster ticker ==')
print(pd.DataFrame({'coef':mf.params,'se':mf.bse,'p':mf.pvalues}).round(5).to_string())
# ---- 3. desil Mom14 (cross-sectional per tanggal) -> selisih peluang naik vs rata-rata hari itu
q=p.copy(); q['up_ex']=q.Up5-q.groupby('Date').Up5.transform('mean'); q['ret_ex']=q.Ret5-q.groupby('Date').Ret5.transform('mean')
for v in ['Mom14','Vol_Surge','Range_Pos']:
    q['dec']=q.groupby('Date')[v].transform(lambda s: pd.qcut(s.rank(method='first'),10,labels=False))
    t=q.groupby('dec').agg(up_ex=('up_ex','mean'),ret_ex=('ret_ex','mean'),n=('up_ex','size'))
    print(f'\n== Desil {v} (per tanggal): selisih peluang naik & return 5h vs rata-rata hari itu ==')
    print((t[['up_ex','ret_ex']]*[100,1]).round(3).T.to_string())
    t.to_csv(f'decile_{v}.csv')
# ---- 4. out-of-sample walk-forward (dengan embargo 5 hari)
dates=sorted(p.Date.unique()); nd=len(dates)
folds=[(100,135),(135,170),(170,nd)]
res=[]
def fitpred(tr,te,cols):
    Xtr=design(tr,cols,False); Xte=design(te,cols,False)
    mm=sm.Logit(tr.Up5,Xtr).fit(disp=0,maxiter=100); return mm.predict(Xte)
for k,(a,b) in enumerate(folds,1):
    tr=p[p.Date.isin(dates[:a-5])]; te=p[p.Date.isin(dates[a:b])]    # embargo 5 hari
    br=tr.Up5.mean(); maj=int(br>=.5); r={'fold':k,'n_train':len(tr),'n_test':len(te),'test_dari':str(dates[a].date()),'test_ke':str(dates[b-1].date())}
    r['acc_baseline']=(te.Up5==maj).mean(); r['logloss_baseline']=log_loss(te.Up5,np.full(len(te),br))
    for name,cols in {'sinyal':base,'pasar':mk,'sinyal+pasar':base+mk}.items():
        pr=fitpred(tr,te,cols)
        r[f'auc_{name}']=roc_auc_score(te.Up5,pr); r[f'acc_{name}']=((pr>.5)==te.Up5).mean(); r[f'logloss_{name}']=log_loss(te.Up5,pr)
        w=pd.DataFrame({'d':te.Date.values,'y':te.Up5.values,'s':pr.values}).groupby('d').apply(lambda g: roc_auc_score(g.y,g.s) if g.y.nunique()>1 else np.nan)
        r[f'auc_withindate_{name}']=w.mean()
    # kekuatan peringkat tiap sinyal tunggal dalam hari yang sama
    for v in ['Mom14','Vol_Surge','Range_Pos','Trigger']:
        w=te.groupby('Date').apply(lambda g: roc_auc_score(g.Up5,g[v]) if g.Up5.nunique()>1 and g[v].nunique()>1 else np.nan)
        r[f'auc_wd_{v}']=w.mean()
    res.append(r)
R=pd.DataFrame(res).set_index('fold').T
print('\n== Walk-forward out-of-sample (embargo 5 hari) =='); print(R.round(4).to_string())
R.to_csv('oos_results.csv')


print("\n" + "="*20 + " [4] m4.py " + "="*20)
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import statsmodels.api as sm
p=pd.read_pickle('sample.pkl'); base=["Mom14","Vol_Surge","Range_Pos","Trigger","ln_Price"]
g=pd.factorize(p.Ticker)[0]; X=design(p,base,True)
m=sm.Logit(p.Up5,X).fit(disp=0,maxiter=100,cov_type='cluster',cov_kwds={'groups':g})
sd=p[CONT].std(); sc={c:(sd[c] if c in sd else 1.0) for c in base}
lab={"Mom14":"Mom14 (per 1 SD)","Vol_Surge":"Vol_Surge (per 1 SD)","Range_Pos":"Range_Pos (per 1 SD)","Trigger":"Trigger (0→1)","ln_Price":"ln_Price (per 1 SD)"}
fig,ax=plt.subplots(figsize=(6.5,3.4))
for i,c in enumerate(base[::-1]):
    b,se=m.params[c]*sc[c],m.bse[c]*sc[c]
    ax.errorbar(np.exp(b),i,xerr=[[np.exp(b)-np.exp(b-1.96*se)],[np.exp(b+1.96*se)-np.exp(b)]],fmt='o',color='#1f4e79',capsize=3)
ax.axvline(1,color='gray',ls='--',lw=1); ax.set_yticks(range(len(base))); ax.set_yticklabels([lab[c] for c in base[::-1]])
ax.set_xlabel('Odds ratio (95% CI, SE cluster per ticker)'); ax.set_title('Logit utama (efek tetap tanggal): peluang naik 5 hari')
plt.tight_layout(); plt.savefig('gambar1_odds_ratio.png',dpi=160); plt.close()
fig,axs=plt.subplots(1,3,figsize=(10,3.2),sharey=True)
for a,v in zip(axs,['Mom14','Vol_Surge','Range_Pos']):
    t=pd.read_csv(f'decile_{v}.csv'); a.bar(t.dec+1,t.up_ex*100,color=np.where(t.up_ex>=0,'#2e7d32','#c62828'))
    a.axhline(0,color='k',lw=.8); a.set_title(v); a.set_xlabel('Desil (1 = terendah)'); a.set_xticks(range(1,11))
axs[0].set_ylabel('Selisih peluang naik (poin %)\nvs rata-rata hari itu')
plt.suptitle('Peluang naik 5 hari per desil sinyal (dibandingkan dalam tanggal yang sama)',fontsize=10); plt.tight_layout(); plt.savefig('gambar2_desil.png',dpi=160); plt.close()
R=pd.read_csv('oos_results.csv',index_col=0)
fig,ax=plt.subplots(figsize=(6.5,3.4)); w=.25
for j,(k,l) in enumerate([('auc_sinyal','Sinyal'),('auc_pasar','Pasar'),('auc_sinyal+pasar','Sinyal + pasar')]):
    ax.bar(np.arange(3)+(j-1)*w,R.loc[k].astype(float).values,w,label=l)
ax.axhline(.5,color='k',ls='--',lw=1); ax.set_ylim(.45,.56); ax.set_xticks(range(3)); ax.set_xticklabels([f"Fold {i}\n{R.loc['test_dari'].iloc[i-1]} s/d {R.loc['test_ke'].iloc[i-1]}" for i in (1,2,3)],fontsize=8)
ax.set_ylabel('AUC out-of-sample'); ax.set_title('Validasi walk-forward (embargo 5 hari)'); ax.legend(fontsize=8)
plt.tight_layout(); plt.savefig('gambar3_oos_auc.png',dpi=160); plt.close(); print('gambar selesai')


print("\n" + "="*20 + " [5] m5.py " + "="*20)
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan
from scipy import stats
base=["Mom14","Vol_Surge","Range_Pos","Trigger","ln_Price"]
p=pd.read_pickle('sample.pkl').sort_values(['Ticker','Date']).reset_index(drop=True)
g=pd.factorize(p.Ticker)[0]
# ---- A. Asumsi OLS (Ret5, efek tetap tanggal)
X=design(p,base,True); o=sm.OLS(p.Ret5,X).fit(); oc=sm.OLS(p.Ret5,X).fit(cov_type='cluster',cov_kwds={'groups':g})
r=o.resid
print('== A. Pemeriksaan asumsi OLS (Ret5, date FE) ==')
bp=het_breuschpagan(r,X); print('Breusch-Pagan: LM=%.1f p=%.4g (F=%.2f p=%.4g)'%(bp[0],bp[1],bp[2],bp[3]))
jb=stats.jarque_bera(r); print('Jarque-Bera: JB=%.1f p=%.4g | skewness=%.3f kurtosis=%.3f (normal=3)'%(jb.statistic,jb.pvalue,stats.skew(r),stats.kurtosis(r,fisher=False)))
d=pd.DataFrame({'t':p.Ticker,'r':r,'ci':p.ci})
for L in [1,2,5,6,10]:
    sh=d.groupby('t').r.shift(L); okk=sh.notna()&(d.ci-d.groupby('t').ci.shift(L)==L)   # hanya hari bursa beruntun
    print(f'  autokorelasi residual lag {L:2d} (dalam ticker, hari beruntun): {d.r[okk].corr(sh[okk]):+.3f}  (n={okk.sum()})')
print('Rasio SE cluster / SE biasa:',{c:round(oc.bse[c]/o.bse[c],2) for c in base})
print('Heteroskedastisitas per kelompok harga (SD residual):',p.assign(r=r).groupby(pd.cut(p.Price,[0,20,100,1e5]),observed=True).r.std().round(3).to_dict())
# ---- B. Sensitivitas penyaringan
print('\n== B. Sensitivitas penyaringan (logit, date FE, cluster ticker) ==')
def fitm(q):
    gg=pd.factorize(q.Ticker)[0]; XX=design(q,base,True)
    return sm.Logit(q.Up5,XX).fit(disp=0,maxiter=100,cov_type='cluster',cov_kwds={'groups':gg})
for lab,kw in {'Utama (warm-up 20, harga>=$5)':{}, 'Warm-up 60 hari':{'warmup':60}, 'Harga >= $1':{'minprice':1.0}, 'Harga >= $10':{'minprice':10.0}}.items():
    q,_=load(**kw); m=fitm(q)
    print(f"{lab:32s} n={len(q):6d} |",' '.join(f"{c}:{m.params[c]:+.4f}(p={m.pvalues[c]:.2f})" for c in base))
# ---- C. Kuadrat Mom14
print('\n== C. Spesifikasi dengan Mom14^2 (logit, date FE) ==')
q=p.copy(); q['Mom14_2']=q.Mom14**2; cols=base+['Mom14_2']
m=sm.Logit(q.Up5,design(q,cols,True)).fit(disp=0,maxiter=100,cov_type='cluster',cov_kwds={'groups':g})
print(pd.DataFrame({'coef':m.params,'se':m.bse,'p':m.pvalues}).loc[cols].round(5).to_string())
b1,b2=m.params['Mom14'],m.params['Mom14_2']; print('Titik balik Mom14 = %.1f %% (peluang naik maksimum di sekitar momentum ini)'%(-b1/(2*b2)))
m0=sm.Logit(q.Up5,design(q,base,True)).fit(disp=0,maxiter=100); lr=2*(m.llf-m0.llf)
print('LR kuadrat vs linear: chi2=%.2f p=%.4g'%(lr,stats.chi2.sf(lr,1)))
print('Wald gabungan Mom14 & Mom14^2: p=%.4g'%float(m.wald_test(np.eye(len(m.params))[[list(m.params.index).index('Mom14'),list(m.params.index).index('Mom14_2')]],scalar=True).pvalue))


print("\n" + "="*20 + " [6] m6.py " + "="*20)
import statsmodels.api as sm
from sklearn.metrics import roc_auc_score, log_loss
p=pd.read_pickle('sample.pkl').sort_values(['Date','Ticker']).reset_index(drop=True); p['Mom14_2']=p.Mom14**2
base=["Mom14","Vol_Surge","Range_Pos","Trigger","ln_Price"]; quad=base+["Mom14_2"]
dates=sorted(p.Date.unique()); nd=len(dates)
print('== Walk-forward: linear vs kuadrat Mom14 ==')
for k,(a,b) in enumerate([(100,135),(135,170),(170,nd)],1):
    tr=p[p.Date.isin(dates[:a-5])]; te=p[p.Date.isin(dates[a:b])]; br=tr.Up5.mean()
    row={'baseline_ll':round(log_loss(te.Up5,np.full(len(te),br)),5)}
    for nm,cols in {'linear':base,'kuadrat':quad}.items():
        m=sm.Logit(tr.Up5,design(tr,cols,False)).fit(disp=0,maxiter=100); pr=m.predict(design(te,cols,False))
        w=pd.DataFrame({'d':te.Date.values,'y':te.Up5.values,'s':pr.values}).groupby('d').apply(lambda g: roc_auc_score(g.y,g.s) if g.y.nunique()>1 else np.nan).mean()
        row[nm]=f"AUC={roc_auc_score(te.Up5,pr):.4f} AUCdalam-hari={w:.4f} LL={log_loss(te.Up5,pr):.5f}"
    print('fold',k,row)

