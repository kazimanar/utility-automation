# SİMÜLASYON verisi üretici — gerçek DCS verisi değildir.
import random, math, csv, os, datetime as dt
OUT=os.environ.get('H2_SIM_OUT',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','dashboard','data'))
random.seed(20261202)
end = dt.datetime(2026,12,2,14,0)
hours = [end - dt.timedelta(hours=h) for h in range(30*24-1,-1,-1)]
N=len(hours)
def ar(n, sd, phi=0.85):
    x=0; out=[]
    for _ in range(n):
        x=phi*x+random.gauss(0,sd*math.sqrt(1-phi**2)); out.append(x)
    return out
t=[i/(N-1) for i in range(N)]               # 0..1 over 30 days
diurnal=[math.sin(2*math.pi*(h.hour-6)/24) for h in hours]
load=[43+1.2*d+v for d,v in zip(diurnal,ar(N,0.8))]
purge_h2=[max(0,9+7*math.sin(2*math.pi*i/(N/4.3))+v) for i,v in enumerate(ar(N,2.5,0.9))]  # kg/h H2 from purge
h2_ref=[0.0102*68.52*l/ (0.0102*100)*1.0 for l in load]  # reformer H2 ~ proportional to load (68.52 kg/h at 100%)
h2_ref=[68.52*l/100*1.0 for l in load]
h2=[a+b for a,b in zip(h2_ref,purge_h2)]
ng_feed=[221.5*l/100 for l in load]
ng_fuel=[34+0.15*(l-43)+v for l,v in zip(load,ar(N,0.6))]
S={}
S['K01']=load
S['K02']=[5.10+v for v in ar(N,0.03)]
S['K03']=[850+v for v in ar(N,1.5,0.6)]
S['K04']=[50+8*ti+v for ti,v in zip(t,ar(N,0.8))]                       # yavaş artış (demo)
S['K05']=[(ng_fuel[i]*11.277+0)/ng_feed[i]*1.0*1000/1000*1.0 for i in range(N)]  # Mcal/kg yaklaşık
S['K05']=[x*(12.0/ (sum(S['K05'])/N)) for x in S['K05']]
S['K06']=[64+v for v in ar(N,1.5)]
S['K07']=[6.2+v for v in ar(N,0.25)]
S['K08']=[-11+v for v in ar(N,0.5,0.5)]
S['K09']=[16+v for v in ar(N,0.4)]
S['K10']=[542+v for v in ar(N,1.0)]                                       # E-1375A kör coil: SP 550 tutulamıyor
S['K11']=[152+v for v in ar(N,2.0)]
S['K12']=[0.98+v for v in ar(N,0.015)]
S['K13']=[360+v for v in ar(N,1.2)]
S['K15']=[45+v for v in ar(N,0.8)]
S['K16']=[170+v for v in ar(N,1.0)]
S['K22']=[74.6+v for v in ar(N,0.6)]
S['K23']=[99.93+v for v in ar(N,0.012)]
S['K25']=h2
S['K26']=[0.0 for _ in range(N)]
S['K27']=[2.0+v for v in ar(N,0.8)]
S['K28']=[0.10+abs(v) for v in ar(N,0.02)]
S['K31']=[(ng_feed[i]+ng_fuel[i])/h2[i] for i in range(N)]
S['K32']=[(ng_feed[i]+ng_fuel[i])/h2_ref[i] for i in range(N)]
S['K33']=[176*(load[i]/43)/h2[i] for i in range(N)]
S['K35']=[1.6+v for v in ar(N,0.3)]
S['K36']=[105+v for v in ar(N,8)]
S['K37']=[41+v for v in ar(N,1.5)]
S['K38']=[248+v for v in ar(N,1.5)]
S['K39']=[65+v for v in ar(N,2.0,0.6)]
S['K41']=[80-47*ti+v for ti,v in zip(t,ar(N,0.3))]                       # tank seviyesi düşüyor
S['K42']=[2.1+v for v in ar(N,0.12)]
S['K43']=[0.32+v for v in ar(N,0.008)]
S['K44']=[360+v for v in ar(N,1.5,0.6)]
# --- v3 (03.12.2026): yeni seriler mevcut ar() çağrılarından SONRA üretilir → eski seriler bayt bayt aynı kalır ---
run2=[1 if h.day%9==0 and 8<=h.hour<14 else 0 for h in hours]           # ara sıra iki C-1350 birlikte çalışıyor
S['K55']=[97+v-1.5*r for v,r in zip(ar(N,0.8),run2)]                     # OEM eğrisine göre %
S['K56']=[493+v for v in ar(N,3.0)]                                      # WHB baca tarafı ΔT
S['K57']=[246+v for v in ar(N,1.5)]                                      # E-1374 NG ısınması
S['K58']=[130+v for v in ar(N,1.5)]                                      # E-1372 proses ΔT
S['K59']=[53+v for v in ar(N,0.8)]                                       # E-1373 BFW ısınması
S['K60']=[6.5+4.0*ti+v for ti,v in zip(t,ar(N,0.3))]                     # son soğutucu yaklaşımı yavaş artıyor (kirlenme demosu)
S['K61']=[68+v for v in ar(N,2.0)]                                       # C-1350 en yakın sinyal / OEM H (%)
S['K52']=[2.4+v for v in ar(N,0.05)]                                     # SCADA bağlanınca gelecek (SİMÜLASYON)
S['K53']=[1.6+v for v in ar(N,0.04)]                                     # SCADA bağlanınca gelecek (SİMÜLASYON)
S['K54']=[18+v for v in ar(N,0.5)]                                       # FT-76002 (SİMÜLASYON)
dq={k:[98]*N for k in S}
# Ürün vent olayı (demo)
ev_vent=[i for i,h in enumerate(hours) if dt.datetime(2026,11,20,10)<=h<dt.datetime(2026,11,20,13)]
for i in ev_vent: S['K25'][i]-=6
# PT-90048 flatline son 6 saat → K12 Q3
for i in range(N-6,N): S['K12'][i]=S['K12'][N-7]; dq['K12'][i]=40
with open(os.path.join(OUT,'sim_kpi.csv'),'w',newline='') as f:
    w=csv.writer(f,lineterminator='\n'); w.writerow(['zaman','kpi_id','deger','dq'])
    for k in S:
        d=3 if k in('K12','K23','K28','K43','K52','K53') else 2
        for i,h in enumerate(hours):
            w.writerow([h.strftime('%Y-%m-%dT%H:%M'),k,round(S[k][i],d),dq[k][i]])
with open(os.path.join(OUT,'sim_olay.csv'),'w',newline='') as f:
    w=csv.writer(f,lineterminator='\n'); w.writerow(['baslangic','bitis','tur','aciklama'])
    w.writerow(['2026-10-31T00:00','','mod','E-1375A bir coil körlü (geçici konfigürasyon)'])
    w.writerow(['2026-11-20T10:00','2026-11-20T13:00','olay','H2 ürün vent açıldı, PIC-90054B (simülasyon)'])
    w.writerow(['2026-12-02T08:00','','dq','PT-90048 flatline (Q3) — K12 DQ 40 (simülasyon)'])
print(N, len(S))
