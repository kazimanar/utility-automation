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
   'Ünitenin toplam NG ithalatı. Q7 eşi çıkarım: B.L. ile FT-90027/FT-90028B arasında başka tüketici olup olmadığı P&ID A3-33208-PRO-022 üzerinde teyit edilmeli'),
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
for _s in 'AB':
    HPU+=[
_r(f'H2.HPU.C-1350{_s}.PKG.ALARM',f'10-XA-13301{_s}','vendor paketi',f'C-1350{_s} ortak alarm','STATUS_ALM',f'C-1350{_s}','PKG',_OPC10,'olay','',_CP,'doğrulanmış',''),
_r(f'H2.HPU.C-1350{_s}.PKG.TRIP',f'10-XSA-13302{_s}','vendor paketi',f'C-1350{_s} ortak trip','STATUS_TRIP',f'C-1350{_s}','PKG',_OPC10,'olay','',_CP,'doğrulanmış','Trip olay listesine girer; kararlı rejim filtresi yalnız X-1370 trip’lerini kullanır'),
_r(f'H2.HPU.C-1350{_s}.MOTORS.STOPPED',f'10-YA-13303{_s}','vendor paketi',f'C-1350{_s} her iki motor durdu','STATUS_RUN',f'C-1350{_s}','MOTORS',_OPC10,'olay','',_CP,'doğrulanmış',''),
    ]

# Sözlüğe alınmayan saha göstergeleri (kutusuz balon).
HPU_LOCAL={
 'Battery limit (07651)':'PG-76567 (NG), PG-76571 + TG-76574 (DMW), TG-76576 + PG-76577 (CWR), PG-76578 + TG-76581 (CWS), PG-76583 + TG-76584 (H2 → network), TG-76585 + PG-76586 (H2 recycle)',
 'Buffer tank (07602)':'PI-76003A (lokal, zeminden okunur), PSV-76004A/B (set 12 barg)',
 'Kompresör paketi (01303)':'FO-13312 (kısıtlama orifisi), PI-13305, PI-13308, PSE/PSV-13306 (set 12 barg), PI-13333',
}
rows+=HPU
