# Elektrik tag'leri + demin sayacı (build_v1.py içinden exec edilir; `rows` listesine ekler). 03.12.2026.
#
# 1) DCS motor gücü/akımı (JI/II): P&ID A3-33208-PRO-022 sayfa görüntülerinden (pdftotext -bbox ile harf–numara eşlemesi).
#    Desen her motorda aynı: YI çalışıyor, YA arıza, JI güç, II akım, YI…C kullanılabilir, YZA trip, HS start/stop.
#    Birim ve aralık P&ID’de yok → BULUNAMADI. Etiket gücü (kW) ekipman datasheet kutusundan, not sütununda.
#    C-1372A/B (JI/II-90127/90132) build_v1.py `extra` içinde zaten var; burada tekrar edilmez.
# 2) SCADA yer tutucuları (kullanıcı kararı D14, 03.12.2026): ekipman başına enerji kurum sunucusuna SCADA’dan geliyor.
#    Sunucu, protokol, tag adları ve eşleme BİLİNMİYOR — sonra tanımlanacak. Şema H2.ELEC.{EKİPMAN}.MOTOR.POWER/.ENERGY.
# 3) FT-76002 tesise giren demin su debisi (kullanıcı beyanı D16; işlenen dokümanlarda geçmiyor).

_PID='P&ID A3-33208-PRO-022 Rev07 sh.{}'
_NF='BULUNAMADI'
_OPCJ='OPC canlı + historian (JI/II: evet, çıkarım)'
def _j(cid,tag,desc,rol,eq,sh,note):
    return [cid,tag,'',desc,rol,eq,'MOTOR',_NF if rol=='POWER' else 'A (çıkarım)',_NF,'','','','','','','',_OPCJ,'1 dk ham / 1 sa kararlı rejim','Q1,Q2,Q3,Q4,Q5','',_PID.format(sh),'doğrulanmış',note]

# (ekipman, açıklama, sayfa, JI numarası, II var mı, etiket gücü notu)
MOTORS=[
('C-1371A','NG kompresörü A (pistonlu)',10,'90117',True,'Datasheet kutusu: hidrolik güç 17 kW; 221.5 kg/h; ΔP 11.1 bar'),
('C-1371B','NG kompresörü B (pistonlu)',10,'90122',True,'Datasheet kutusu: hidrolik güç 17 kW; 221.5 kg/h; ΔP 11.1 bar'),
('G-1371A','BFW pompası A',5,'90137',True,'Datasheet kutusu: 2 m³/h, 23.8 bar, sürücü 11 kW'),
('G-1371B','BFW pompası B',5,'90142',True,'Datasheet kutusu: 2 m³/h, 23.8 bar, sürücü 11 kW'),
('G-1372A','Quench su pompası A',6,'90147',True,'Datasheet kutusu: 1.134 m³/h, sürücü 7.4 kW'),
('G-1372B','Quench su pompası B',6,'90152',True,'Datasheet kutusu: 1.134 m³/h, sürücü 7.4 kW'),
('G-1373A','Dozaj pompası G-1373A',13,'90148',False,'Etiket gücü BULUNAMADI; LI-90340 tankıyla ilişkisi çıkarım'),
('G-1373B','Dozaj pompası G-1373B',13,'90149',False,'Etiket gücü BULUNAMADI'),
('G-1374A','Dozaj pompası G-1374A',13,'90153',False,'Etiket gücü BULUNAMADI; LI-90346 tankıyla ilişkisi çıkarım'),
('G-1374B','Dozaj pompası G-1374B',13,'90154',False,'Etiket gücü BULUNAMADI'),
('G-1380B','C-1371 ön yağlama pompası (G-1380B)',10,'90116',False,'Datasheet kutusu: 0.55 kW'),
('G-1390B','C-1371 ön yağlama pompası (G-1390B)',10,'90119',False,'Datasheet kutusu: 0.55 kW'),
('E-1394','NG ortak soğutucu fanı',10,'90115',False,'Datasheet kutusu: 0.75 kW'),
('E-1380','Kompresör yağ soğutucu fanı E-1380',10,'90124',False,'Datasheet kutusu: 0.511 kW'),
('E-1390','Kompresör yağ soğutucu fanı E-1390',10,'90125',False,'Datasheet kutusu: 0.511 kW'),
]
ELEC=[]
for eq,d,sh,n,ii,note in MOTORS:
    sec='FEED' if eq.startswith(('C-1371','G-1380','G-1390','E-1394','E-1380','E-1390')) else ('BFW' if eq.startswith(('G-1371','G-1373','G-1374')) else 'SHIFT')
    ELEC.append(_j(f'H2.{sec}.{eq}.MOTOR.POWER',f'20-JI-{n}',f'{d} motor gücü','POWER',eq,sh,note))
    if ii: ELEC.append(_j(f'H2.{sec}.{eq}.MOTOR.CURRENT',f'20-II-{n}',f'{d} motor akımı','CURRENT',eq,sh,''))

# SCADA yer tutucuları — tüm elektrik tüketicileri (DCS’te JI olmayanlar dahil)
_SC='SCADA (kurum sunucusu) — sunucu/protokol/tag eşlemesi sonra tanımlanacak (D14)'
SCADA_EQ=[(e,d,_PID.format(sh)+(f'; DCS Q7: JI-{n}' if n else '')) for e,d,sh,n,ii,note in MOTORS]+[
('C-1372A','ID fan A',_PID.format(4)+'; DCS Q7: JI-90127'),('C-1372B','ID fan B',_PID.format(4)+'; DCS Q7: JI-90132'),
('F-1378','C-1371 yağ tankı ısıtıcısı (1 kW)',_PID.format(10)+'; DCS’te yalnız YI-90120 (çalışıyor)'),
('E-1382','Karter ısıtıcısı E-1382 (0.5 kW)',_PID.format(10)+'; DCS’te yalnız YI-90121'),
('E-1392','Karter ısıtıcısı E-1392 (0.5 kW)',_PID.format(10)+'; DCS’te yalnız YI-90123'),
('C-1350A','HPU H2 kompresörü A','OEM IO listesi V-1033005041-C-1350A-0008 (güç/akım sinyali yok)'),
('C-1350B','HPU H2 kompresörü B','OEM IO listesi V-1033005041-C-1350A-0008 (güç/akım sinyali yok)'),
]
for eq,d,kanit in SCADA_EQ:
    for rol,u,dsc in (('POWER','kW','anlık güç'),('ENERGY','kWh','enerji sayacı')):
        ELEC.append([f'H2.ELEC.{eq}.MOTOR.{rol}','SCADA: BİLİNMİYOR','',f'{d} — {dsc} (SCADA)',rol,eq,'MOTOR',u+' (çıkarım)','','','','','','','','',_SC,
                     '15 dk / saatlik enerji (çıkarım; SCADA çözünürlüğü BİLİNMİYOR)','Q1,Q2,Q4; Q7: DCS JI varsa' if 'JI-' in kanit else 'Q1,Q2,Q4',
                     (kanit.split('DCS Q7: ')[1] if 'DCS Q7: ' in kanit else ''),kanit,'çıkarım (kaynak kullanıcı beyanı, 03.12.2026)',
                     'Besleme yolu açık uçlu: veritabanı görünümü / API / dışa aktarım sonra seçilecek'])
ELEC.append(['H2.UTIL.BL.DMW.FLOW','FT-76002','FT-76002','Tesise giren demin su debisi (sayaç)','FLOW','BL','DMW','BİLİNMİYOR','BİLİNMİYOR','','','','','','','',
             'BİLİNMİYOR — kaynak (DCS/OPC mı SCADA mı) teyit edilmeli','1 dk ham / günlük toplam','Q1,Q2,Q3,Q4,Q5','',
             'Kullanıcı beyanı 03.12.2026 (D16); işlenen dokümanlarda geçmiyor (HPU BL P&ID 07651’de DMW hattında yalnız PT/TT-76572/76575)','çıkarım (kullanıcı beyanı)',
             'Önek, birim ve P&ID yeri teyit edilmeli. K54 özgül demin tüketiminin girdisi'])
rows+=ELEC
