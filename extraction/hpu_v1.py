# HPU P&ID'lerinden tag satırları (build_v1.py içinden exec edilir; `rows` listesine ekler).
#
# Kaynaklar:
#   Battery_limit_HPU_PID.pdf      10330-20-120-PI-07651 Rev04 (14.02.2025)  "HPU BATTERY LIMIT - 1"
#   HPU_Buffer_Tank_PID.pdf        10330-20-120-PI-07602 Rev02 (14.02.2025)  "H2 BUFFER TANK" F-1351
#   HPU_Compressor_Package_PID.pdf 10330-20-120-PI-01303 Rev04               "PURIFICATION - HYDROGEN COMPRESSION" C-1350A/B
#
# pdftotext çıktısında enstrüman harfleri ile numaraları ayrı satırlara düşüyor; bu yüzden eşleştirme
# otomatik yapılmadı. Her satır, sayfa görüntüsü (pdftoppm 300–500 dpi) üzerinde balon balon okunarak yazıldı.
# Kutulu balon = DCS göstergesi, kutusuz = saha göstergesi (PG/TG/lokal PI). Saha göstergeleri sözlüğe
# alınmadı; listesi HPU_LOCAL'da (manifest için).
#
# Önek: BL ve buffer tank P&ID'leri "unit code" öneki ister → 20- (O&M: 20-PG-76571).
#       Kompresör paketi P&ID'si açıkça "ALL THE INSTRUMENTS TAGS TO BE PREFIXED BY 10-" der → 10-.
# Alarm List Rev02'de bu tag'lerin hiçbiri yok → birim, aralık ve alarm değerleri BULUNAMADI.
# Balonda alarm harfi (H/L) görünüyorsa ilgili sütuna "var (değer BULUNAMADI)" yazıldı.

_BL='P&ID 10330-20-120-PI-07651 Rev04 (HPU Battery Limit)'
_BT='P&ID 10330-20-120-PI-07602 Rev02 (F-1351 H2 Buffer Tank)'
_CP='P&ID 10330-20-120-PI-01303 Rev04 (C-1350A/B H2 kompresör paketi)'
_NF='BULUNAMADI'
_VAR='var (değer BULUNAMADI)'
_OPC20='OPC canlı + historian (PI/FI kuralı: evet)'
_OPC20T='OPC canlı + historian (TI: evet, çıkarım)'
_OPC10='BİLİNMİYOR — vendor paketi (10- önek); OPC erişimi teyit edilmeli'

def _r(cid,tag,elem,desc,rol,eq,st,kaynak,dq,q7,kanit,guven,note,alm=('','','','','',''),sp=''):
    return [cid,tag,elem,desc,rol,eq,st,_NF,_NF,*alm,sp,kaynak,'1 dk ham / 1 sa kararlı rejim',dq,q7,kanit,guven,note]

_A_H=('','','',_VAR,'','')
_A_L=('','',_VAR,'','','')
_A_HL=('','',_VAR,_VAR,'','')

HPU=[
# --- Battery limit (unit 20 utility girişleri) ---
_r('H2.UTIL.BL.NG_IMP.PRESS','20-PI-76568','20-PT-76568','NG ithal hattı basıncı (B.L.)','PRESS','BL','NG_IMP',_OPC20,'Q1,Q2,Q3,Q4,Q5','',_BL,'doğrulanmış',''),
_r('H2.UTIL.BL.NG_IMP.FLOW','20-FI-76569','20-FT-76569','NG ithal debisi (B.L., ham)','FLOW','BL','NG_IMP',_OPC20,'Q1,Q2,Q3,Q4,Q5,Q6','FT-90027 + FT-90028B (+ ölçülmeyen pilot) — K51',_BL,'doğrulanmış',
   'Ünitenin toplam NG ithalatı. B.L. ile FT-90027/FT-90028B arasında başka NG tüketicisi yok (kullanıcı teyidi 03.12.2026, D13) → K51 Q7 eşi doğrulanmış'),
_r('H2.UTIL.BL.NG_IMP.FLOW_COMP','20-FY-76569','—','NG ithal debisi P/T kompanzasyonu (PI-76568, TI-76570 girdili)','FLOW_CALC','BL','NG_IMP',
   'OKUNAMIYOR (çıkarım: FY bloğu kuralı) — hesap servisinde FT-76569 + PT-76568 + TT-76570 ile yeniden hesaplanır','girdilerinin en kötüsü','',_BL,'çıkarım',
   'Kullanıcı teyidi yalnız X-1370 FY bloklarını kapsıyor; bu bloğun durumu sorulmalı'),
_r('H2.UTIL.BL.NG_IMP.TOTAL','20-FQ-76569','—','NG ithal sayacı (toplayıcı)','TOTAL','BL','NG_IMP','BİLİNMİYOR — toplayıcı bloğu; okunabilirlik teyit edilmeli','Q1,Q2','',_BL,'doğrulanmış',''),
_r('H2.UTIL.BL.NG_IMP.TEMP','20-TI-76570','20-TT-76570 / TE-76570','NG ithal hattı sıcaklığı (B.L.)','TEMP','BL','NG_IMP',_OPC20T,'Q1,Q2,Q3,Q4,Q5','',_BL,'doğrulanmış',''),
_r('H2.UTIL.BL.DMW.PRESS','20-PI-76572','20-PT-76572','Demin su basıncı (B.L.)','PRESS','BL','DMW',_OPC20,'Q1,Q2,Q3,Q4,Q5','',_BL,'doğrulanmış','Lokal PG-76571 aynı hatta (O&M §BFW dolum adımı 3)'),
_r('H2.UTIL.BL.DMW.TEMP','20-TI-76575','20-TT-76575 / TE-76575','Demin su sıcaklığı (B.L.)','TEMP','BL','DMW',_OPC20T,'Q1,Q2,Q3,Q4,Q5','',_BL,'doğrulanmış',''),
_r('H2.UTIL.BL.CWS.PRESS','20-PI-76579','20-PT-76579','Soğutma suyu besleme basıncı (B.L.)','PRESS','BL','CWS',_OPC20,'Q1,Q2,Q3,Q4,Q5','',_BL,'doğrulanmış',''),
_r('H2.UTIL.BL.CWS.FLOW','20-FI-76580','20-FT-76580','Soğutma suyu besleme debisi (B.L.)','FLOW','BL','CWS',_OPC20,'Q1,Q2,Q3,Q4,Q5','',_BL,'doğrulanmış','CWR hattında DCS göstergesi yok (yalnız TG-76576, PG-76577)'),
_r('H2.UTIL.BL.CWS.TEMP','20-TI-76582','20-TT-76582 / TE-76582','Soğutma suyu besleme sıcaklığı (B.L.)','TEMP','BL','CWS',_OPC20T,'Q1,Q2,Q3,Q4,Q5','',_BL,'doğrulanmış','CWR sıcaklığı yalnız lokal TG-76576 → CW ısı yükü DCS’ten hesaplanamaz'),
_r('H2.UTIL.BL.LN2.PRESS','20-PI-76587','20-PT-76587','LP azot basıncı (B.L.)','PRESS','BL','LN2',_OPC20,'Q1,Q2,Q3,Q4,Q5','',_BL,'doğrulanmış',''),
_r('H2.UTIL.BL.LN2.FLOW','20-FI-76589','20-FT-76589 (termal kütle)','LP azot debisi (B.L.)','FLOW','BL','LN2',_OPC20,'Q1,Q2,Q3,Q4,Q5','',_BL,'doğrulanmış','Termal kütlesel debimetre (P&ID not 7)'),
# --- F-1351 H2 buffer tank ---
_r('H2.HPU.F-1351.H2_BUF.PRESS_CTRL','20-PIC-76003','20-PT-76003','H2 buffer tank basınç kontrolü — yük kaskadının ana kontrolörü','PRESS_CTRL','F-1351','H2_BUF',
   'OPC PV okunur; SP/OP okunabilirliği çıkarım','Q1,Q2,Q3,Q4,Q5','',_BT+'; Kontrol narratifi §FY-90239 (OP → FY-90239 → SP FIC-90180); Start-up narratifi §7.11','doğrulanmış',
   'OP (0–100 %) PTA’nın H2 talebidir: FY-90239 bunu 20.9–75.2 kg/h’e çevirip FIC-90180 SP’si yapar. OP okunursa K25 talep takibinin girdisi olur. Tank: dizayn 12 barg / 80 °C, işletme 8.8 barg / 40 °C, PSV-76004A/B set 12 barg',
   sp='8.8 barg işletme basıncı (P&ID ekipman tablosu; SP değil)'),
# --- C-1350A/B H2 kompresör paketi (10- önek) ---
_r('H2.HPU.C-1350.SUCT.PRESS_CTRL','10-PICA-13330','10-PT-13330 / PCV-13330','H2 kompresör emiş basınç kontrolü (ters etkili)','PRESS_CTRL','C-1350','SUCT',_OPC10,'Q1,Q2,Q3,Q4,Q5','PIC-76003 PV (aynı hat, PCV-13330 öncesi)',_CP,'doğrulanmış','Balon: REV, H ve L alarm işaretli',alm=_A_HL),
_r('H2.HPU.C-1350.SUCT.FLOW','10-FQI-13313','10-FT-13313 (Coriolis)','Kompresörlere giden H2 kütle debisi (Coriolis) + toplayıcı','FLOW','C-1350','SUCT',_OPC10,'Q1,Q2,Q3,Q4,Q5,Q6','FT-90180k — K50 (kararlı rejimde; buffer envanter değişimi hariç)',_CP,'doğrulanmış',
   'Coriolis kütlesel debi: P/T/MW kompanzasyonu gerektirmez. FE-90180 hesap sayfası bulunamadığı için FT-90180k’nın bağımsız referansı olabilir (K22, K27, K31–K33)'),
_r('H2.HPU.C-1350.SUCT.TEMP','10-TI-13314','10-TT-13314','Kompresör emiş H2 sıcaklığı','TEMP','C-1350','SUCT',_OPC10,'Q1,Q2,Q3,Q4,Q5','TI-90179 (çıkarım)',_CP,'doğrulanmış',''),
_r('H2.HPU.C-1350.DIS.PRESS','10-PIA-13304','10-PT-13304','HP H2 basma başlığı basıncı (D-1301’e)','PRESS','C-1350','DIS',_OPC10,'Q1,Q2,Q3,Q4,Q5','',_CP,'doğrulanmış','Balonda alarm işareti var; harfi sayfa görüntüsünde kesik → yönü teyit edilmeli',alm=_A_H),
_r('H2.HPU.C-1350.DIS.XV_POS','10-GI-13344','10-GS-13344','HP H2 çıkış izolasyon vanası XV-13344 konum göstergesi','VALVE_POS','C-1350','DIS',_OPC10,'Q1,Q2','',_CP,'doğrulanmış','Açık/kapalı (GS-13344 O/C)'),
_r('H2.HPU.C-1350.DIS.XV_CMD','10-HS-13344','I-247 → SOV-13344','XV-13344 el anahtarı (AUTO/CLOSE)','HAND_SW','C-1350','DIS',_OPC10,'olay','',_CP,'doğrulanmış','I-247 interlock’u üzerinden SOV-13344’ü sürer'),
_r('H2.HPU.C-1350.N2_PURGE.FLOW_SW_1','10-FIS-13315','10-FIS-13315','Kompresör azot süpürme debi anahtarı (düşük alarm FA-13315)','FLOW_SW','C-1350','N2_PURGE',_OPC10,'olay','',_CP,'doğrulanmış','',alm=_A_L),
_r('H2.HPU.C-1350.N2_PURGE.FLOW_SW_2','10-FIS-13316','10-FIS-13316','Kompresör azot süpürme debi anahtarı (düşük alarm FA-13316)','FLOW_SW','C-1350','N2_PURGE',_OPC10,'olay','',_CP,'doğrulanmış','',alm=_A_L),
_r('H2.HPU.F-1352.N2_IN.FLOW','10-FIA-13331','10-FT-13331','F-1352 drenaj potuna LP azot debisi','FLOW','F-1352','N2_IN',_OPC10,'Q1,Q2,Q3,Q4','',_CP,'doğrulanmış','',alm=_A_L),
_r('H2.HPU.F-1352.LIQ.LEVEL','10-LIA-13332','10-LT-13332','F-1352 H2 kompresör drenaj potu seviyesi','LEVEL','F-1352','LIQ',_OPC10,'Q1,Q2,Q3,Q4','',_CP,'doğrulanmış','',alm=_A_L),
]
# --- C-1350A/B OEM IO listesi (V-1033005041-C-1350A-0008 Rev E, Sundyne) ---
# A kompresörü 133xx, B kompresörü 135xx (IO listesi). Alarm/trip değerleri OEM’dir (Alarm List Rev02’de yok;
# limit önceliğinde OEM geçerli). SYSTEM = DCS → okunur (çıkarım); ESD/MMS → DCS yansıması teyitsiz.
# Çelişki C9: P&ID 01303 B kompresörünü "13301 B / 13302 B / 13303 B" ve YA-13303’ü "BOTH MOTORS STOPPED" gösterir;
# IO listesinde B = 13501/13502/13503 ve YA = "Compressor Running". IO listesi esas alındı; DCS ekibi teyit etmeli.
_IO='OEM IO listesi V-1033005041-C-1350A-0008 Rev E (Sundyne)'
_OPC_DCS='OPC: evet (çıkarım — IO listesinde SYSTEM=DCS; vendor paketi sinyalinin aynı OPC’de olduğu teyitsiz)'
_OPC_ESD='BİLİNMİYOR — IO listesinde SYSTEM=ESD; DCS/OPC yansıması teyitsiz'
_OPC_MMS='BİLİNMİYOR — IO listesinde SYSTEM=MMS (makine izleme); DCS/OPC yansıması teyitsiz'
_C9='Çelişki C9: P&ID 01303 bu sinyali "{p}" diye gösteriyor; IO listesindeki ad esas alındı, DCS ekibi teyit etmeli'
def _io(cid,tag,elem,desc,rol,eq,st,birim,rng,alm,sysk,dq='Q1,Q2,Q3,Q4,Q5',note='',q7=''):
    opc={'DCS':_OPC_DCS,'ESD':_OPC_ESD,'MMS':_OPC_MMS}[sysk]
    r=_r(cid,tag,elem,desc,rol,eq,st,opc,dq,q7,_IO,'doğrulanmış',note,alm=alm)
    r[7]=birim; r[8]=rng
    return r
def _a(H='',L='',HH='',LL='',TLL='',THH=''):
    return (TLL,LL,L,H,HH,THH)
for _s,_n in (('A',3),('B',5)):
    e=f'C-1350{_s}'; c=f'H2.HPU.{e}'
    def T(pfx,num): return f'10-{pfx}-13{_n}{num}'
    HPU+=[
_io(f'{c}.SUCT_KO.PRESS',T('PT','50'),T('PT','50'),f'{e} emiş KO potu basıncı','PRESS',e,'SUCT_KO','barg','0–30',_a(H='10',L='7.5'),'DCS',q7='PIC-13330 PV (aynı emiş başlığı, çıkarım)',
    note='K55 eğri performansının emiş basıncı girdisi (barg + 1.013 → bara)'),
_io(f'{c}.SUCT_KO.PRESS_SIS',T('PZT','51')+'A/B/C',T('PZT','51')+'A/B/C',f'{e} emiş KO potu basıncı (ESD, 2oo3)','PRESS_SIS',e,'SUCT_KO','barg','0–30',_a(THH='11',TLL='7.0'),'ESD'),
_io(f'{c}.SUCT_FILTER.DP',T('PDT','52'),T('PDT','52'),f'{e} emiş filtresi ΔP','DP',e,'SUCT_FILTER','barg (IO listesi birimi)','0–6',_a(H='0.2'),'DCS'),
_io(f'{c}.SUCT_KO.TEMP',T('TT','53'),T('TT','53'),f'{e} emiş KO potu sıcaklığı','TEMP',e,'SUCT_KO','ºC','0–100',_a(H='65'),'DCS'),
_io(f'{c}.SUCT_KO.LEVEL',T('LT','54'),T('LT','54'),f'{e} emiş KO potu seviyesi','LEVEL',e,'SUCT_KO','inH2O','0–24',_a(H='18'),'DCS'),
_io(f'{c}.INTERSTAGE.PRESS',T('PT','55'),T('PT','55'),f'{e} ara kademe damperi basıncı','PRESS',e,'INTERSTAGE','barg','0–55',_a(H='35'),'DCS'),
_io(f'{c}.INTERSTAGE.PRESS_SIS',T('PZT','56')+'A/B/C',T('PZT','56')+'A/B/C',f'{e} ara kademe basıncı (ESD, 2oo3)','PRESS_SIS',e,'INTERSTAGE','barg','0–55',_a(THH='37'),'ESD'),
_io(f'{c}.INTERSTAGE.TEMP_SIS',T('TZT','57')+'A/B/C',T('TZT','57')+'A/B/C',f'{e} ara kademe sıcaklığı (ESD, 2oo3)','TEMP_SIS',e,'INTERSTAGE','ºC','0–200',_a(THH='180'),'ESD'),
_io(f'{c}.INTERSTAGE.TEMP',T('TT','58'),T('TT','58'),f'{e} ara kademe damperi sıcaklığı','TEMP',e,'INTERSTAGE','ºC','0–200',_a(H='170'),'DCS'),
_io(f'{c}.STAGE1_HEAD.PRESS_SIS',T('PZT','59')+'A/B/C',T('PZT','59')+'A/B/C',f'{e} 1. kademe kafa (head) basıncı (ESD, 2oo3)','PRESS_SIS',e,'STAGE1_HEAD','barg','0–2',_a(THH='1'),'ESD'),
_io(f'{c}.STAGE1_HEAD.PRESS',T('PT','60'),T('PT','60'),f'{e} 1. kademe kafa (head) basıncı','PRESS',e,'STAGE1_HEAD','barg','0–2',_a(H='0.6'),'DCS',note='Diyafram kafası sızıntı izleme basıncı (çıkarım: OEM açıklaması yalnız "Stage 1 Head Pressure")'),
_io(f'{c}.CRANKCASE.OIL_PRESS',T('PT','61'),T('PT','61'),f'{e} karter yağ basıncı','PRESS',e,'CRANKCASE','barg','0–5',_a(H='0.9'),'DCS',
    note='IO listesinde alarm "H:0.9" yazılı; yağ basıncında düşük alarm beklenirdi → yön OEM’den teyit edilmeli'),
_io(f'{c}.CRANKCASE.OIL_PRESS_SIS',T('PZT','62')+'A/B/C',T('PZT','62')+'A/B/C',f'{e} karter yağ basıncı (ESD, 2oo3)','PRESS_SIS',e,'CRANKCASE','barg','0–5',_a(THH='0.7 (IO: "H", yön teyitsiz)'),'ESD',
    note='IO listesinde "H:0.7 … Trip"; düşük yağ basıncı trip’i olması daha olası (çıkarım) → OEM teyidi'),
_io(f'{c}.CRANKCASE.VIB',T('VT','63'),T('VT','63'),f'{e} karter titreşim hızı (velocity)','VIB',e,'CRANKCASE','g (IO listesi birimi)','0–5',_a(THH='2.0'),'MMS'),
_io(f'{c}.STAGE2_HEAD.PRESS_SIS',T('PZT','64')+'A/B/C',T('PZT','64')+'A/B/C',f'{e} 2. kademe kafa basıncı (ESD, 2oo3)','PRESS_SIS',e,'STAGE2_HEAD','barg','0–2',_a(THH='1'),'ESD'),
_io(f'{c}.STAGE2_HEAD.PRESS',T('PT','65'),T('PT','65'),f'{e} 2. kademe kafa basıncı','PRESS',e,'STAGE2_HEAD','barg','0–2',_a(H='0.6'),'DCS'),
_io(f'{c}.CRANKCASE.OIL_TEMP',T('TT','66'),T('TT','66'),f'{e} karter yağ sıcaklığı','TEMP',e,'CRANKCASE','ºC','0–100',_a(H='80'),'DCS'),
_io(f'{c}.LUBE_COOLER_IN.TEMP',T('TT','67'),T('TT','67'),f'{e} yağ soğutucu girişi sıcaklığı','TEMP',e,'LUBE_COOLER_IN','ºC','0–100',_a(H='60'),'DCS',
    note='Giriş H 60 < çıkış H 80 (IO listesi olduğu gibi); giriş/çıkış etiketleri OEM’den teyit edilmeli'),
_io(f'{c}.LUBE_COOLER_OUT.TEMP',T('TT','68'),T('TT','68'),f'{e} yağ soğutucu çıkışı sıcaklığı','TEMP',e,'LUBE_COOLER_OUT','ºC','0–100',_a(H='80'),'DCS'),
_io(f'{c}.INTERCOOLER.TEMP',T('TT','71'),T('TT','71'),f'{e} E-1363{_s} ara soğutucu (gaz çıkışı) sıcaklığı','TEMP',e,'INTERCOOLER','ºC','0–120',_a(H='55'),'DCS',
    note='IO listesinde B kompresörü için de "E-1363A" yazılı (çıkarım: E-1363B)' if _s=='B' else ''),
_io(f'{c}.INTERCOOLER.TEMP_SIS',T('TZT','72')+'A/B/C',T('TZT','72')+'A/B/C',f'{e} ara soğutucu sıcaklığı (ESD, 2oo3)','TEMP_SIS',e,'INTERCOOLER','ºC','0–120',_a(THH='60'),'ESD'),
_io(f'{c}.LUBE_FILTER.DP',T('PDT','73'),T('PDT','73'),f'{e} yağ filtresi ΔP','DP',e,'LUBE_FILTER','barg (IO listesi birimi)','0–2',_a(H='0.7',L='0.5'),'DCS'),
_io(f'{c}.DIS.PRESS',T('PT','74'),T('PT','74'),f'{e} basma damperi basıncı','PRESS',e,'DIS','barg','0–120',_a(H='103'),'DCS',
    note='Eğri basma basıncı 97.0 bara (≈ 96 barg); K55 geçerlilik koşulu'),
_io(f'{c}.DIS.PRESS_SIS',T('PZT','75')+'A/B/C',T('PZT','75')+'A/B/C',f'{e} basma basıncı (ESD, 2oo3)','PRESS_SIS',e,'DIS','barg','0–120',_a(THH='107'),'ESD',
    note='IO listesinde C kanalı "10-PZT-135675C" yazılmış (yazım hatası)' if _s=='B' else ''),
_io(f'{c}.DIS.TEMP',T('TT','76'),T('TT','76'),f'{e} basma damperi sıcaklığı','TEMP',e,'DIS','ºC','0–210',_a(H='175'),'DCS',
    note='IO listesinde "10-TT-13576B" yazılmış (yazım hatası)' if _s=='B' else ''),
_io(f'{c}.DIS.TEMP_SIS',T('TZT','77')+'A/B/C',T('TZT','77')+'A/B/C',f'{e} basma sıcaklığı (ESD, 2oo3)','TEMP_SIS',e,'DIS','ºC','0–210',_a(THH='185'),'ESD'),
_io(f'{c}.CW.FLOW_SW',T('FS','23'),T('FS','23'),f'{e} soğutma suyu akış anahtarı (19 L/min)','FLOW_SW',e,'CW','L/min','—',('',)*6,'DCS',dq='olay'),
_io(f'{c}.MOTOR_DE.TEMP',T('TE','96')+'A/B',T('TE','96')+'A/B',f'{e} motor tahrik tarafı yatak sıcaklığı (RTD)','TEMP',e,'MOTOR_DE','ºC','0–150',_a(H='93',HH='104'),'MMS'),
_io(f'{c}.MOTOR_NDE.TEMP',T('TE','98')+'A/B',T('TE','98')+'A/B',f'{e} motor serbest taraf yatak sıcaklığı (RTD)','TEMP',e,'MOTOR_NDE','ºC','0–150',_a(H='93',HH='104'),'MMS'),
_io(f'{c}.MOTOR_NDE.VIB',T('VE','95'),T('VE','95'),f'{e} motor NDE titreşimi (Y probu)','VIB',e,'MOTOR_NDE','mils','0–50',_a(H='1.9',HH='2.5'),'MMS'),
_io(f'{c}.MOTOR_DE.VIB',T('VE','97'),T('VE','97'),f'{e} motor DE titreşimi (Y probu)','VIB',e,'MOTOR_DE','mils','0–50',_a(H='1.9',HH='2.5'),'MMS'),
_io(f'{c}.PKG.ALARM',T('XA','01'),'LCP 10-'+e.replace('-','')+'-LPC-001',f'{e} kompresör alarmda','STATUS_ALM',e,'PKG','—','Off/On',('',)*6,'DCS',dq='olay',
    note=_C9.format(p='13301B') if _s=='B' else ''),
_io(f'{c}.PKG.TRIP',T('XSA','02'),'LCP 10-'+e.replace('-','')+'-LPC-001',f'{e} kompresör trip oldu','STATUS_TRIP',e,'PKG','—','Off/On',('',)*6,'DCS',dq='olay',
    note=('Trip olay listesine girer; kararlı rejim filtresi yalnız X-1370 trip’lerini kullanır. '+(_C9.format(p='13302B') if _s=='B' else '')).strip()),
_io(f'{c}.PKG.RUNNING',T('YA','03'),'LCP 10-'+e.replace('-','')+'-LPC-001',f'{e} kompresör çalışıyor','STATUS_RUN',e,'PKG','—','Off/On',('',)*6,'DCS',dq='olay',
    note=_C9.format(p=('13303B' if _s=='B' else '13303')+' — BOTH MOTORS STOPPED')+'. K55’te çalışan kompresör sayısı bu sinyalden'),
_io(f'{c}.LCP.ESTOP',T('XSA','99'),'LCP',f'{e} acil durdurma','STATUS_TRIP',e,'LCP','—','Off/On',('',)*6,'DCS',dq='olay'),
    ]
# Sözlüğe alınmayan saha göstergeleri (kutusuz balon).
HPU_LOCAL={
 'Battery limit (07651)':'PG-76567 (NG), PG-76571 + TG-76574 (DMW), TG-76576 + PG-76577 (CWR), PG-76578 + TG-76581 (CWS), PG-76583 + TG-76584 (H2 → network), TG-76585 + PG-76586 (H2 recycle)',
 'Buffer tank (07602)':'PI-76003A (lokal, zeminden okunur), PSV-76004A/B (set 12 barg)',
 'Kompresör paketi (01303)':'FO-13312 (kısıtlama orifisi), PI-13305, PI-13308, PSE/PSV-13306 (set 12 barg), PI-13333',
}
rows+=HPU
