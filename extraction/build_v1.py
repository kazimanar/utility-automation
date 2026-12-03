import os
HERE=os.path.dirname(os.path.abspath(__file__))
TXT=os.environ.get('H2_TXT_DIR',os.path.join(HERE,'..','source_txt'))+'/'
OUT=os.path.join(HERE,'output')+'/'
DOCS=os.path.join(HERE,'..','docs')+'/'
import json,re
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
A=json.load(open(OUT+'alarms.json'))
AL='Alarm List Rev02 (A3-33208-PRO-028, 20.10.2026)'
# number -> (section, equipment, stream)
M={'90001':('BFW','F-1377','DA_TANK'),'90002':('BFW','F-1377','DA_TANK'),'90003':('BFW','G-1371','BFW_DIS'),'90008':('BFW','E-1373','BFW_OUT'),
'90009':('STM','E-1372','BLOWDOWN'),'90011':('STM','E-1372','DRUM'),'90013':('STM','E-1372','DRUM'),'90014':('FUR','BURNER','NG_FUEL'),'90028':('FUR','BURNER','NG_FUEL'),
'90015':('FUR','FUEL_SKID','NG_FUEL'),'90016':('BFW','F-1377','DA'),'90018':('FEED','C-1371','NG_DIS'),'90019':('REF','E-1371','STEAM_PROC'),'90021':('STM','E-1372','STEAM_DA'),
'90022':('STM','E-1372','STEAM_HDR'),'90023':('BFW','F-1377','DA'),'90024':('FEED','BL','NG_BL'),'90025':('FEED','C-1371','NG_DIS'),'90026':('FEED','C-1371','NG_DIS'),
'90027':('FEED','E-1374','NG_FEED'),'90029':('FEED','E-1374','NG_HOT'),'90030':('BFW','F-1377','DA_TANK'),'90031':('FEED','D-1371','BED'),'90033':('REF','E-1371','STEAM_PROC'),
'90034':('REF','E-1371','MIX_IN'),'90035':('REF','E-1371','MIX_IN'),'90036':('SHIFT','E-1377','QUENCH_OUT'),'90037':('FUR','BURNER','NG_PILOT'),'90038':('FUR','BURNER','NG_FUEL'),
'90040':('STM','E-1372','STEAM_HDR'),'90041':('REF','E-1371','SYNGAS_OUT'),'90042':('REF','E-1371','SYNGAS_OUT'),'90043':('SHIFT','D-1372','INLET'),'90045':('SHIFT','D-1372','BED'),
'90047':('SHIFT','D-1372','OUTLET'),'90048':('SHIFT','D-1372','INLET'),'90049':('COOL','E-1372','SYNGAS_OUT'),'90053':('COOL','F-1374','SYNGAS'),'90059':('FEED','BL','NG_BL'),
'90062':('PSA','F-1372','OFFGAS'),'90063':('FUR','BURNER','OFFGAS'),'90064':('FUR','BURNER','OFFGAS'),'90065':('PSA','F-1378','H2_PURGE'),'90066':('STM','F-1375','BLOWDOWN'),
'90067':('FUR','E-1371','RADIANT'),'90068':('FUR','E-1375','FLUE_OUT'),'90069':('FUR','E-1372','FLUE_OUT'),'90070':('REF','E-1371','MIX_IN'),'90071':('FUR','E-1371','RADIANT'),
'90072':('FUR','E-1371','FLUE_RAD_OUT'),'90073':('COOL','F-1374','SYNGAS'),'90074':('REF','E-1378','BFW_INJ'),'90075':('COOL','F-1374','LIQ'),'90076':('COOL','F-1374','LIQ'),
'90082':('SHIFT','E-1377','QUENCH_W'),'90083':('PSA','F-1372','OFFGAS'),'90084':('PSA','F-1371','FEED'),'90085':('SHIFT','E-1377','QUENCH_W'),'90086':('FUR','E-1371','RADIANT'),
'90087':('FUR','E-1371','RADIANT'),'90088':('FUR','BURNER','OFFGAS'),'90089':('FUR','E-1375','FLUE_IN'),'90091':('STM','E-1372','STEAM_OUT'),'90092':('STM','E-1372','BFW_IN'),
'90097':('STM','E-1379','STEAM_EXP'),'90098':('FEED','E-1374','NG_FEED'),'90170':('PSA','F-1371','FEED'),'90171':('PSA','F-1371','FEED'),'90172':('PSA','F-1371','FEED'),
'90177':('PSA','F-1371','ADS_OUT'),'90178':('PSA','F-1371','H2_PROD'),'90179':('PSA','F-1371','H2_PROD'),'90180':('PSA','F-1371','H2_PROD'),'90054':('PSA','F-1371','H2_PROD'),
'90206':('FUR','BURNER','TOTAL_HEAT'),'90232':('REF','E-1371','S_C'),'90277':('BFW','G-1371','BFW_DIS'),'90278':('SHIFT','E-1377','QUENCH_W'),'90279':('SHIFT','G-1372','QUENCH_DIS'),
'90340':('BFW','DOSING','O2_SCAV'),'90346':('BFW','DOSING','PHOSPHATE'),'90311':('FEED','C-1371','LUBE_TANK'),'90332':('FEED','C-1371','NG_DIS')}
for n in ['90300','90302','90303','90304','90316','90317','90318','90324','90325','90326','90327']: M[n]=('FEED','C-1371{S}','')
SUB={'90300':'SUCT_FILTER','90302':'NG_SUCT','90303':'NG_SUCT','90304':'NG_DIS','90316':'LUBE','90317':'LUBE','90318':'LUBE','90324':'COMP','90325':'MOTOR','90326':'BEARING','90327':'BEARING'}
ROLE={'F':'FLOW','P':'PRESS','PD':'DP','T':'TEMP','L':'LEVEL','A':'ANALYZER','V':'VIB','FF':'RATIO'}
def role(t,desc):
    l=t.split('-')[1]
    if l.startswith('FF'): return 'S_C_RATIO'
    if l.startswith('PD'): r='DP'
    elif l[0]=='A': r={'90009':'COND','90072':'O2','90178':'H2_PURITY'}[re.search(r'\d{5}',t).group()]
    elif l[0]=='V': r='VIB'
    elif l.startswith('FY') and '90206' in t: r='HEAT_RELEASE'
    else: r=ROLE.get(l[0],l)
    if 'C' in l[1:] and l[0] not in 'A': r+='_CTRL'
    return r
DQ={'FLOW':'Q1,Q2,Q3,Q4,Q5,Q6','PRESS':'Q1,Q2,Q3,Q4,Q5','TEMP':'Q1,Q2,Q3,Q4,Q5','LEVEL':'Q1,Q2,Q3,Q4','DP':'Q1,Q2,Q3,Q4'}
q7={'90027':'FZT-90098; Σ FT-90027+FT-90028B ↔ FI-76569 (K51)','90180':'FQI-13313 Coriolis, HPU (K50)','90098':'FT-90027','90019':'FZT-90033','90033':'FT-90019','90022':'PZT-90040A/B/C','90040':'PT-90022','90041':'TZE-90042A/B/C','90042':'TE-90041 + 2oo3 kendi arası',
'90067':'TZE-90086','90086':'TE-90067','90025':'PZT-90018','90018':'PT-90025','90024':'PZT-90059','90059':'PT-90024','90075':'LZT-90076','90076':'LT-90075','90011':'LZT-90013','90013':'LT-90011',
'90002':'LZT-90001','90001':'LT-90002','90073':'TE-90170','90170':'TZE-90073','90084':'PT-90172 / PZT-90053','90172':'PT-90084','90053':'PT-90084','90071':'PZT-90087A/B/C','90087':'PT-90071 + 2oo3','90232':'FY-90232A ↔ FZY-90232B','90063':'PZT-90088','90088':'PT-90063','90014':'PZT-90038','90038':'PT-90014'}
rows=[]
for r in A:
    t=r['tag']; n=re.search(r'\d{5}',t).group(); suf=t[-1] if t[-1] in 'ABCD' and n not in('90014','90062','90054','90067','90028','90232') else ''
    sec,eq,st=M.get(n,('?','?','?'))
    if '{S}' in eq: eq=eq.replace('{S}',suf); st=SUB[n]; 
    rl=role(t,r['desc'])
    if n=='90177': eq='F-1371'+suf
    cid=f"H2.{sec}.{eq}.{st}.{rl}".replace('..','.')
    lim=lambda v: v.split()[-1] if v else ''
    comb=(r['SP']+' '+r['range']).strip(); mm=re.search(r'(\(-?\d+\)|-?\d+(?:[.,]\d+)?)\s*-\s*\d+(?:[.,]\d+)?\s*$',comb)
    rng=mm.group(0).strip() if mm else ''; spv=(comb[:mm.start()] if mm else comb).strip()
    if n in ('90025','90302','90303','90304') and suf: eq='C-1371'+suf
    note='Rev bulutu: iki değerden sonuncusu geçerli (üstü çizili eski)' if any(len(r[k].split())>1 for k in ['TLL','THH','L','H']) else ''
    rows.append([cid,t,r['meas'] or '',r['desc'],rl,eq,st,r['unit'],rng,lim(r['TLL']),lim(r['LL']),lim(r['L']),lim(r['H']),lim(r['HH']),lim(r['THH']),spv.split()[-1] if spv and re.fullmatch(r'[\d.,\s]+',spv) else spv,
      'OPC canlı + historian','1 dk ham / 1 sa kararlı rejim',DQ.get(rl.replace('_CTRL',''),'Q1,Q2,Q4'),q7.get(n,''),f"{AL}; P&ID {r['pid']}",'doğrulanmış',note])
extra=[
['H2.STM.E-1379.STEAM_EXP.FLOW','20-FT-90020','','İhraç buharı debisi (PTA LP BL)','FLOW','E-1379','STEAM_EXP','kg/h','BULUNAMADI','','','','','','','','OPC canlı + historian','1 dk','Q1-Q6','','Kontrol narratifi §3.3.1.6 (FY-90020); P&ID sh.4; O&M Tablo 3-2 (546.3 tas./176 normal)','doğrulanmış','Alarm listesinde yok → OPC eşleme teyidi gerek'],
['H2.PSA.F-1371.H2_PROD.PRESS','20-PT-90181','','H2 ürün başlığı basıncı','PRESS','F-1371','H2_PROD','barg','BULUNAMADI','','','','','','','8.5 (narratif)','OPC','1 dk','Q1-Q5','PT-90054','Kontrol narratifi §3.4.2.6; FY-90180 kompanzasyon girdisi','doğrulanmış','Alarm listesi PIC-90054 için PT-90054 gösteriyor → çelişki C4'],
['H2.FUR.C-1372A.MOTOR.POWER','20-JI-90127','','ID fan A motor gücü','POWER','C-1372A','MOTOR','BULUNAMADI','','','','','','','','','OPC','1 dk','Q1-Q5','','P&ID sh.4 (JI/II-90127)','doğrulanmış','Birim/aralık dokümanda yok'],
['H2.FUR.C-1372A.MOTOR.CURRENT','20-II-90127','','ID fan A motor akımı','CURRENT','C-1372A','MOTOR','A?','','','','','','','','','OPC','1 dk','Q1-Q5','','P&ID sh.4','doğrulanmış',''],
['H2.FUR.C-1372B.MOTOR.POWER','20-JI-90132','','ID fan B motor gücü','POWER','C-1372B','MOTOR','BULUNAMADI','','','','','','','','','OPC','1 dk','Q1-Q5','','P&ID sh.4','doğrulanmış',''],
['H2.FUR.C-1372B.MOTOR.CURRENT','20-II-90132','','ID fan B motor akımı','CURRENT','C-1372B','MOTOR','A?','','','','','','','','','OPC','1 dk','Q1-Q5','','P&ID sh.4','doğrulanmış',''],
['H2.REF.E-1371.LOAD.CAPACITY','20-HC-90225','','Tesis kapasitesi (OP)','LOAD_SP','E-1371','LOAD','%','30-105','','','','','','','ext. SP FIC-90180','OPC','1 dk','Q1,Q2','','Kontrol narratifi §3.1.1.6','doğrulanmış','Rampa ≤2 %/dk'],
['H2.REF.E-1371.S_C.SP','20-HC-90226','','S/C ayar değeri','RATIO_SP','E-1371','S_C','mol/mol','3-7','','','','','','','3 (tasarım)','OPC','1 dk','Q1,Q2','','Kontrol narratifi §3.1.1.6','doğrulanmış',''],
['H2.STM.E-1372.STEAM_GEN.FLOW','20-FY-90223','','Toplam üretilen buhar (hesap)','FLOW_CALC','E-1372','STEAM_GEN','kg/h','','','','','','','','','OPC (DCS hesap bloğu)','1 dk','girdilerinin en kötüsü','','Kontrol narratifi §3.3.1.6','doğrulanmış',''],
['H2.FUR.BURNER.OFFGAS.HEAT','20-FY-90242','','Offgas ısı salımı (hesap)','HEAT_CALC','BURNER','OFFGAS','Gcal/h','','','','','','','','','OPC (DCS hesap)','1 dk','manuel LHV/MW → tahmini','','Kontrol narratifi §3.2.1.2','doğrulanmış','HC-90236 LHV ve HC-90237 MW manuel'],
['H2.FUR.BURNER.NG_FUEL.HEAT','20-FY-90205','','NG yakıt ısı salımı (hesap)','HEAT_CALC','BURNER','NG_FUEL','Gcal/h','','','','','','','','','OPC (DCS hesap)','1 dk','manuel LHV → tahmini','','Kontrol narratifi §3.2.1.2','doğrulanmış','HC-90235 LHV manuel (tasarım 11277 kcal/kg)'],
['H2.PSA.F-1376.H2_PURGE.FLOW','FI-13225 (PTA)','','PTA H2 purge debisi','FLOW','PTA F-1376','H2_PURGE','kg/h','','','','','','','','','OPC (PTA DCS)','1 dk','Q1-Q5','','Kontrol narratifi FY-90192 girdisi','doğrulanmış','Başka ünitenin tag’i; OPC erişimi teyit'],
['H2.PSA.F-1376.H2_PURGE.H2_FLOW','20-FY-90192','','Purge kaynaklı H2 (hesap)','FLOW_CALC','PTA F-1376','H2_PURGE','kg/h','','','','','','','','','OPC (DCS hesap)','1 dk','HC-90190 manuel kesir → tahmini','','Kontrol narratifi','doğrulanmış',''],
['H2.MANUAL.*.HC','20-HC-90235/90236/90237/90169/90190','','Manuel girdiler: NG LHV, offgas LHV, offgas MW, PSA besleme MW, purge H2 kesri','MANUAL','—','—','','','','','','','','','','OPC (DCS)','olay','değişiklik kaydı; yaşı >30 gün → DQ uyarı','','Kontrol narratifi','doğrulanmış','LIMS analizine göre güncellenmeli (narratif Ek-1)'],
]
rows+=extra
rows.append(['H2.REF.E-1371.S_C.RATIO','20-FY-90232A','','S/C oranı (DCS hesap bloğu)','RATIO_CALC','E-1371','S_C','mol/mol','0-10','','','2.7','','','','','OPC canlı + historian','1 dk ham / 1 sa kararlı rejim','Q1,Q2,Q3; Q7: hesap servisi yedek S/C ve FZY-90232B','FFZI-90232B','Kontrol narratifi §3.1.2; kullanıcı teyidi 02.12.2026 (OPC’de okunuyor)','doğrulanmış','Okunabilen tek FY hesap bloğu'])
rows.append(['H2.FUR.BURNER.NG_FUEL.FLOW','20-FT-90028B','','Brülör NG yakıt debisi (ham)','FLOW','BURNER','NG_FUEL','kg/h','','','','','','','','','OPC canlı + historian','1 dk ham / 1 sa kararlı rejim','Q1,Q2,Q3,Q4,Q5','Σ FT-90027+FT-90028B ↔ FI-76569 (K51)','P&ID sh.2 (FT/FI-90028B)','doğrulanmış','FY-90028B okunamadığı için ham sinyal'])
for r in rows:
    t=r[1]
    if t=='20-FY-90232A':
        continue  # okunabilen tek FY bloğu (kullanıcı teyidi 02.12.2026)
    if re.search(r'-(FY|FFZ|FFZI|HC)-|HC-|FY-90192',t) or t.startswith('20-HC'):
        r[16]='OKUNAMIYOR — hesap servisinde yeniden hesaplanır'; r[21]='doğrulanmış (kullanıcı, 02.12.2026)'
    elif any(t.startswith('20-'+p) for p in ('FIC','PIC','TIC','LIC','PDIC','FFIC')):
        r[16]='OPC PV okunur; SP/OP okunabilirliği çıkarım'
exec(open(os.path.join(HERE,'hpu_v1.py')).read())  # HPU P&ID'leri (BL 07651, F-1351 07602, C-1350 01303) + C-1350 OEM IO listesi
exec(open(os.path.join(HERE,'elec_v1.py')).read())  # DCS JI/II motorlar, SCADA yer tutucuları, FT-76002
rows+=[['H2.LAB.F-1371.H2_PROD.'+p,'LIMS: Hydrogen/'+n,'','LIMS H2 ürün '+n,'LAB_'+p,'F-1371','H2_PROD',u,'','','','',h,'','','','LIMS','günlük 09:00; as-of max 24 sa','birim tutarlılığı; Q8',q,'LIMS numune 153832 (26.11.2026)','doğrulanmış','Birim sütunu % görünüyor; spesifikasyon bandı ppm’e uyuyor → teyit' if p in('O2','CO','CO2') else ''] for p,n,u,h,q in [('PURITY','Purity','%','99.8 (L)','AT-90178'),('O2','Oxygen','% (?)','400 (spec üst)',''),('N2','Nitrogen','%','0.1',''),('CO','Carbon monoxide','% (?)','10',''),('CO2','Carbon dioxide','% (?)','10','')]]
for pt,nm,st in [('HTS_IN','HTS Giriş','D-1372.INLET'),('SEP_OUT','Separatör Çıkış','F-1374.SYNGAS'),('PSA_IN','PSA Giriş','F-1371.FEED')]:
    for c in ['CH4','O2','CO','CO2','H2','BALANS']:
        rows.append(['H2.FIELD.'+st+'.'+c,'SAHA: '+nm+' / '+c,'portatif analizör','Saha portatif ölçüm '+nm+' '+c,'FIELD_'+c,st.split('.')[0],st.split('.')[1],'% kuru','','','','','','','','','SAHA kayıt ekranı','düzensiz (1–2/gün); as-of max 48 sa','Q9 toplam %100±1; O2>0.10 → numune şüpheli','','Saha ölçüm ekran görüntüsü 02–12.11.2026','doğrulanmış','Separatör çıkışında H2/balans sütunları ekran görüntüsünde kesik' if pt=='SEP_OUT' else ''])
for p in ['Reformer Sıcaklığı','HTS Bed Sıcaklığı','Doğalgaz Akışı','Hidrojen Üretimi','İşletme Yükü','S/C oranı']:
    m={'HTS Bed Sıcaklığı':('20-TZI-90045','doğrulanmış (kullanıcı, 02.12.2026)'),'Reformer Sıcaklığı':('20-TZI-90042A/B/C 2oo3 medyanı; Q7: TE-90041','doğrulanmış (P&ID sh.2, Alarm Not 7)')}.get(p,('teyit edilmedi','çıkarım'))
    rows.append(['H2.FIELD.LOG.'+p,'SAHA: '+p,'','Operatörün kayıt anında DCS’ten aldığı değer','FIELD_LOG','—','—','','','','','','','','','','SAHA kayıt ekranı','kayıt anı','yalnız çapraz kontrol (Q7); KPI girdisi değil',m[0],'Saha ölçüm ekran görüntüsü',m[1],'DCS karşılığı: '+m[0]])
H=['canonical_id','dcs_tag','ölçüm_elemanı','açıklama','rol','ekipman','akım/kademe','birim','LRV-URV','TRIP LL','ALM LL','ALM L','ALM H','ALM HH','TRIP HH','SP','kaynak','örnekleme/agregasyon','DQ kuralları','Q7 eşi','kanıt','güven','not']
exec(open(os.path.join(HERE,'kpi_v1.py')).read())
KH=['kpi_id','ad','formül','girdiler','durum','varsayım','birim','kararlı rejim şartı','eşik / tasarım ref.','eşik kaynağı','panel','katman']
wb=Workbook()
def sheet(ws,H,R):
    ws.append(H)
    for c in ws[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='305496'); c.alignment=Alignment(wrap_text=True,vertical='top')
    for r in R: ws.append(r)
    for col in ws.columns: ws.column_dimensions[col[0].column_letter].width=min(45,max(10,max(len(str(c.value or '')) for c in col)*0.9))
    ws.freeze_panes='B2'
ws=wb.active; ws.title='Okuyun'
for l in ['H2 Ünitesi (X-1370) — Utility Takip Panosu, Tag / KPI / Ölçüm boşluğu sözlüğü v1','Üretim: 02.12.2026 — Faz 4 cevaplarıyla güncellendi. Eşlik eden doküman: H2 Ünitesi (X-1370) — Utility Takip Panosu Spesifikasyonu',
'Ek kaynaklar: LIMS numune 153832 (26.11.2026); Saha portatif ölçüm kaydı 02–12.11.2026',
'İşlenen dokümanlar: Alarm List Rev02 (20.10.2026); Cause&Effect Rev04 (19.10.2026); Safeguarding Narrative Rev03 (20.10.2026); P&ID A3-33208-PRO-022 Rev07 (as-built 10.12.2024, sh.7 16.10.2026);',
'Control Narrative A4-33208-PRO-025 Rev00 (30.11.2022); O&M Manual A4-33208-PRO-018 Rev00; Start-up Narrative Rev00; H&MB A4-33208-PRO-027 Rev C (04/04/2022, 4 vaka);',
'PSA Operation Manual V-3320802010-0033 Rev D; E-1375 DS Rev B; E-1374 DS Rev B; Burner API DS Rev B; Burner Performance Curves Rev B; Catalyst DS/SDS Rev A (metin çıkmadı)',
'HPU P&ID: 10330-20-120-PI-07651 Rev04 (Battery Limit), 10330-20-120-PI-07602 Rev02 (F-1351 H2 Buffer Tank), 10330-20-120-PI-01303 Rev04 (C-1350A/B kompresör paketi, 10- önek). Eşleştirme sayfa görüntüsünden; Alarm List Rev02’de yok → limitler BULUNAMADI.',
'KPI formüllerinde FT-xxxxx, ilgili FIC/FI döngüsünün ham transmitter OPC item’ıdır. Kompanzasyon (P/T/MW) hesap servisinde yapılır ve formülde k ile gösterilir (ör. FT-90180k).',
'C-1350 OEM: IO listesi V-1033005041-C-1350A-0008 Rev E (A 133xx, B 135xx; DCS/ESD/MMS); performans eğrisi V-1033005041-C-1350A-0023 Rev A (9H-338-235, 97.0 bara, 307 rpm). Elektrik: SCADA yer tutucuları (H2.ELEC.*) — kaynak eşlemesi sonra.',
'Alarm listesinde iki değer görünen hücrelerde rev bulutu: ilk değer üstü çizili, ikinci değer geçerli (sayfa görüntüsüyle teyit edildi).']: ws.append([l])
sheet(wb.create_sheet('Tag_Sozlugu'),H,rows)
sheet(wb.create_sheet('KPI_Yetenek'),KH,K)
sheet(wb.create_sheet('Olcum_Boslugu'),['eksik ölçüm','kaybedilen/zayıflayan KPI','etki','öneri','öncelik'],G)
for ws_ in wb.worksheets[1:]:
    ws_.auto_filter.ref=ws_.dimensions
wb.save(DOCS+'H2_takip_panosu_v1.xlsx')
from collections import Counter
print(len(rows),Counter(k[4] for k in K))
