# CLAUDE.md — H2 Ünitesi (X-1370) Utility Takip Panosu

Bu dosya, claude.ai sohbetinde (Hydrogen Plant projesi, 02–04.12.2026) yapılan işi Claude Code'a devreder. Okuyucu: bu repo üzerinde çalışacak Claude Code ve SASA PTA OSBL utility mühendisleri.

## 0. Bu repoda çalışırken uyulacak kurallar

1. **Varsayım yok, yalnız doküman.** Orijinaller `source_pdf/` içinde; `source_txt/` onların metin çıkarımıdır, şüphede PDF sayfasına bak. Tag, limit, setpoint, tasarım değeri uydurma. Her sayı `data/tags.csv` → `kanıt` sütununda ya da `source_txt/` içinde bir dokümana dayanmalı. Kaynağı olmayan değer `BİLİNMİYOR` veya `çıkarım` diye işaretlenir.
2. **Limit önceliği:** Alarm List Rev02 (A3-33208-PRO-028, 20.10.2026) > OEM > datasheet > işletme talimatı (O&M / kontrol narratifi).
3. **Salt okunur.** Hiçbir kod DCS'e yazmaz. Setpoint önerisi yalnız "öneri + vardiya amiri/MOC onayı" metni olarak çıkar.
4. **Hesabı deterministik servis yapar, LLM yalnız yorumlar.** LLM'e ham seri verilmez; hesaplanmış KPI özeti + olay listesi + DQ raporu verilir.
5. **Kanonik ID:** `H2.{BÖLÜM}.{EKİPMAN}.{AKIM}.{ROL}` (ör. `H2.REF.E-1371.S_C.RATIO`). Yeni tag eklerken bu şemayı koru.
6. **DQ < 70 → gri.** Gri KPI diğer sinyallere bakılmadan "veri şüpheli" gösterilir.
7. Yayındaki pano **simülasyon verisi** gösteriyor (bkz. §7). Gerçek veriyle karıştırma.

## 1. Proje amacı

SASA PTA tesisindeki H2 ünitesi X-1370 (tek hatlı SMR + HTS + PSA; PSA, sentez gazı ile PTA hidrojenasyon purge'ünü birlikte işler) için:

- belgeye dayalı bir sistem modeli, tag sözlüğü ve 51 KPI'lık yetenek matrisi,
- DCS/OPC + historian + LIMS + saha portatif ölçümleriyle beslenen 4 katmanlı takip panosu (L0 veri sağlığı, L1 operatör, L2 mühendis, L3 yönetim),
- panonun çıktısını yorumlayan kurum içi LLM promptu.

Hedef platform: kurum içi sunucu + kurum içi LLM. Şu an elimizde: spesifikasyon, sözlükler, çalışan bir pano prototipi (Claude Data artifact) ve simülatör. **Canlı OPC bağlantısı ve hesap servisi henüz yazılmadı.**

## 2. Mimari

```
DCS ──OPC (5–10 s)──┐
Historian (1 dk ham; 1 sa kararlı-rejim agregası; günlük medyan) ──┤
LIMS (yalnız H2 ürün, günlük 09:00) ──┤──► HESAP SERVİSİ (deterministik) ──► KPI tablosu + DQ + olaylar ──► PANO (L0–L3)
SAHA portatif kayıt ekranı (HTS giriş, separatör çıkış, PSA giriş; kuru %; 1–2/gün) ──┘                          └──► LLM (L2 teşhis, 07:00 vardiya özeti; JSON çıktı)
```

**Hesap servisi** DCS hesap bloklarının yerine geçer (okunamayan FY/HC blokları burada yeniden hesaplanır):

| Hesap | DCS'teki karşılığı (okunamaz) | Girdi |
|---|---|---|
| Isı salımı | FY-90205, FY-90242, FY-90206 | FT-90028B, FT-90064; NG LHV H&MB'den; offgas LHV PSA giriş bileşimi − ürün farkından |
| Toplam / ihraç buharı | FY-90223, FY-90222 | FT-90019, FT-90020, FT-90021, FT-90074 |
| PSA debi kompanzasyonu | FY-90171, FY-90064, FY-90180 | ham FT + PT-90172 + TT-90170 + SAHA PSA giriş bileşimi (FE hesap sayfaları BULUNAMADI → H&MB tasarım vakası) |
| Purge payı | FY-90192 | SAHA CO2 + balans, FI-13225 |
| S/C | **FY-90232A OKUNUR** → K02 doğrudan tag'den | Yedek hesap yalnız Q7 çapraz kontrol (NG karbon sayısı 1.0387, H&MB) |

**Durum mantığı** (pano + servis aynı kuralı kullanır; bir KPI'nın durumu üç sinyalin en kötüsü):

1. Mutlak limit (Alarm Rev02): aşılırsa kırmızı; `v ≥ ref + 0.9·(H − ref)` ise sarı.
2. Tasarım/referans sapması: normalize KPI'lar (K04, K12, K15, K20, K22, K31) H&MB'nin yüke en yakın vakasıyla karşılaştırılır (yük < %50 → Normal vaka, üstü → Tasarım). Bu bir **referans**, işletme baseline'ı değil.
3. Eğim ve SPC: 14 günlük Theil–Sen eğimi (%/hafta) + EWMA λ = 0.2. 2σ → sarı; 3σ ve 3 gün sürerse → kırmızı. σ son 30 günün kararlı rejim verisinden. SAHA kaynaklı KPI'larda EWMA kayıt bazlı, en az 10 kayıt.

**Kararlı rejim:** yük (FT-90027 / 221.5 kg/h) ≥ %35, son 30 dk FT-90027 değişim katsayısı < %5, son 2 saatte trip/devreye alma yok. E-1375A körleme dönemi ayrı mod.

**DQ kodları Q1–Q9** (ayrıntı `data/tags.csv` → `DQ kuralları`):
- Q7 çapraz kontrol eşleri (ör. FY-90232A ↔ FZY-90232B, TT-90170 ↔ TZE-90073). HPU'dan iki debi eşi L0 KPI'sı olarak izlenir: K50 (FT-90180k ↔ FT-13313 Coriolis) ve K51 (FT-76569k ↔ FT-90027 + FT-90028B). Mutlak eşikleri yok (enstrüman doğruluk sınıfı BİLİNMİYOR); yalnız EWMA 2σ → sarı.
- Q8: LIMS saflığı ile AT-90178'in aynı saatteki kararlı değeri farkı > 0.05 puan → şüpheli.
- Q9 (SAHA): bileşen toplamı 100 ± 1 dışında → kayıt reddedilir; sentez gazında O2 > 0.10 → hava almış, DQ ≤ 50; HTS karbon dengesi: `(CH4+CO+CO2)_giriş / (1 + X·CO_giriş)` ile separatör `(CH4+CO+CO2)` farkı > 1.5 puan → iki kayıt da şüpheli.
- As-of yaşı: SAHA ≤ 48 sa, LIMS ≤ 24 sa; daha eskiyse KPI gri.

**Temel formüller:**
- HTS CO dönüşümü: `X = (yi − yo) / (yi·(1 + yo))` (yi = HTS giriş kuru CO, yo = separatör çıkış kuru CO, kesir).
- PTA purge payı (PSA beslemesi, kuru molar): `1 − (CO2_PSA − 1.49) / (CO2_sep − 1.49)` (purge CO2 %1.49, H&MB akım 050).

## 3. OPC server bağlantı detayları

| Alan | Değer |
|---|---|
| Endpoint URL | **BİLİNMİYOR** — sohbette hiç verilmedi |
| Namespace / namespace index | **BİLİNMİYOR** |
| Protokol (OPC UA mı DA mı) | **BİLİNMİYOR** — dokümanlarda yalnız "OPC" geçiyor |
| Güvenlik politikası, kimlik doğrulama, sertifika | **BİLİNMİYOR** |
| Node ID biçimi (DCS tag → OPC node eşlemesi) | **BİLİNMİYOR**. Sözlükteki `dcs_tag` alarm listesindeki adlardır (`20-` önekli, ör. `20-FIC-90027`); OPC'deki item adının aynı olduğu doğrulanmadı |
| Erişim | Salt okunur |
| Örnekleme | 5–10 s canlı (L1); historian 1 dk ham |

**Kullanıcının teyit ettiği okunabilirlik (02.12.2026):**
- Okunur: FT, PT, FI ham sinyalleri; **FY-90232A** (S/C, tek okunabilen FY bloğu).
- Okunmaz: diğer FY hesap blokları, HC elle giriş blokları, PSA adım durumu.
- Çıkarım (teyit bekliyor): TT, LT, AT, JI/II okunur kabul edildi; kontrolör SP/OP ve trip sinyallerinin okunabilirliği bilinmiyor (K08, K10, K25, K26, K34, K44 etkilenir).

Bağlantı kodu yazılmadan önce DCS ekibinden alınması gerekenler: endpoint, namespace, node ID örneği (en az bir FT ve FY-90232A için), kimlik bilgisi yöntemi, SP/OP/trip item'larının listesi.

### 3.1 OPC tag listesi (tag sözlüğünden üretildi)

"evet (çıkarım)" = kullanıcının FT/PT/FI teyidine dahil değil; okunur kabul edildi. Tam sütunlar (LRV-URV, alarm/trip limitleri, SP, DQ kuralları, kanıt) için `data/tags.csv`.

| DCS tag | canonical_id | birim | OPC okunur mu |
|---|---|---|---|
| 20-LZI-90001 | H2.BFW.F-1377.DA_TANK.LEVEL | % | evet (çıkarım) |
| 20-LIC-90002 | H2.BFW.F-1377.DA_TANK.LEVEL_CTRL | % | PV evet; SP/OP teyitsiz |
| 20-PZI-90003 | H2.BFW.G-1371.BFW_DIS.PRESS | barg | evet |
| 20-TIC-90008 | H2.BFW.E-1373.BFW_OUT.TEMP_CTRL | ºC | PV evet; SP/OP teyitsiz |
| 20-AIC-90009 | H2.STM.E-1372.BLOWDOWN.COND | μS/cm | evet (çıkarım) |
| 20-LIC-90011 | H2.STM.E-1372.DRUM.LEVEL_CTRL | % | PV evet; SP/OP teyitsiz |
| 20-LZI-90013 | H2.STM.E-1372.DRUM.LEVEL | % | evet (çıkarım) |
| 20-PI-90014 | H2.FUR.BURNER.NG_FUEL.PRESS | barg | evet |
| 20-PIC-90014A | H2.FUR.BURNER.NG_FUEL.PRESS_CTRL | barg | PV evet; SP/OP teyitsiz |
| 20-PIC-90014B | H2.FUR.BURNER.NG_FUEL.PRESS_CTRL | barg | PV evet; SP/OP teyitsiz |
| 20-FIC-90028 | H2.FUR.BURNER.NG_FUEL.FLOW_CTRL | kg/h | PV evet; SP/OP teyitsiz |
| 20-TI-90015 | H2.FUR.FUEL_SKID.NG_FUEL.TEMP | ºC | evet (çıkarım) |
| 20-PI-90016 | H2.BFW.F-1377.DA.PRESS | barg | evet |
| 20-PZI-90018 | H2.FEED.C-1371.NG_DIS.PRESS | barg | evet |
| 20-FIC-90019 | H2.REF.E-1371.STEAM_PROC.FLOW_CTRL | kg/h | PV evet; SP/OP teyitsiz |
| 20-FI-90021 | H2.STM.E-1372.STEAM_DA.FLOW | kg/h | evet |
| 20-PIC-90022 | H2.STM.E-1372.STEAM_HDR.PRESS_CTRL | barg | PV evet; SP/OP teyitsiz |
| 20-PIC-90023 | H2.BFW.F-1377.DA.PRESS_CTRL | barg | PV evet; SP/OP teyitsiz |
| 20-PI-90024 | H2.FEED.BL.NG_BL.PRESS | barg | evet |
| 20-PI-90025 | H2.FEED.C-1371.NG_DIS.PRESS | barg | evet |
| 20-TI-90026 | H2.FEED.C-1371.NG_DIS.TEMP | ºC | evet (çıkarım) |
| 20-FIC-90027 | H2.FEED.E-1374.NG_FEED.FLOW_CTRL | kg/h | PV evet; SP/OP teyitsiz |
| 20-FY-90028B | H2.FUR.BURNER.NG_FUEL.FLOW | kg/h | HAYIR → hesap servisi |
| 20-TIC-90029 | H2.FEED.E-1374.NG_HOT.TEMP_CTRL | ºC | PV evet; SP/OP teyitsiz |
| 20-TI-90030 | H2.BFW.F-1377.DA_TANK.TEMP | ºC | evet (çıkarım) |
| 20-TI-90031 | H2.FEED.D-1371.BED.TEMP | ºC | evet (çıkarım) |
| 20-FZI-90033 | H2.REF.E-1371.STEAM_PROC.FLOW | kg/h | evet |
| 20-TIC-90034 | H2.REF.E-1371.MIX_IN.TEMP_CTRL | ºC | PV evet; SP/OP teyitsiz |
| 20-PT-90035 | H2.REF.E-1371.MIX_IN.PRESS | barg | evet |
| 20-TZI-90036 | H2.SHIFT.E-1377.QUENCH_OUT.TEMP | ºC | evet (çıkarım) |
| 20-PZI-90037 | H2.FUR.BURNER.NG_PILOT.PRESS | barg | evet |
| 20-PZI-90038 | H2.FUR.BURNER.NG_FUEL.PRESS | barg | evet |
| 20-PZI-90040 | H2.STM.E-1372.STEAM_HDR.PRESS | barg | evet |
| 20-TIC-90041 | H2.REF.E-1371.SYNGAS_OUT.TEMP_CTRL | ºC | PV evet; SP/OP teyitsiz |
| 20-TZI-90042A | H2.REF.E-1371.SYNGAS_OUT.TEMP | ºC | evet (çıkarım) |
| 20-TZI-90042B | H2.REF.E-1371.SYNGAS_OUT.TEMP | ºC | evet (çıkarım) |
| 20-TZI-90042C | H2.REF.E-1371.SYNGAS_OUT.TEMP | ºC | evet (çıkarım) |
| 20-TIC-90043 | H2.SHIFT.D-1372.INLET.TEMP_CTRL | ºC | PV evet; SP/OP teyitsiz |
| 20-TZI-90045 | H2.SHIFT.D-1372.BED.TEMP | ºC | evet (çıkarım) |
| 20-TI-90047 | H2.SHIFT.D-1372.OUTLET.TEMP | ºC | evet (çıkarım) |
| 20-PI-90048 | H2.SHIFT.D-1372.INLET.PRESS | barg | evet |
| 20-TI-90049 | H2.COOL.E-1372.SYNGAS_OUT.TEMP | ºC | evet (çıkarım) |
| 20-PZI-90053 | H2.COOL.F-1374.SYNGAS.PRESS | barg | evet |
| 20-PZI-90059 | H2.FEED.BL.NG_BL.PRESS | barg | evet |
| 20-PIC-90062A | H2.PSA.F-1372.OFFGAS.PRESS_CTRL | barg | PV evet; SP/OP teyitsiz |
| 20-PIC-90062B | H2.PSA.F-1372.OFFGAS.PRESS_CTRL | barg | PV evet; SP/OP teyitsiz |
| 20-PI-90063 | H2.FUR.BURNER.OFFGAS.PRESS | barg | evet |
| 20-FIC-90064 | H2.FUR.BURNER.OFFGAS.FLOW_CTRL | kg/h | PV evet; SP/OP teyitsiz |
| 20-PI-90065 | H2.PSA.F-1378.H2_PURGE.PRESS | barg | evet |
| 20-TI-90066 | H2.STM.F-1375.BLOWDOWN.TEMP | ºC | evet (çıkarım) |
| 20-TI-90067 | H2.FUR.E-1371.RADIANT.TEMP | ºC | evet (çıkarım) |
| 20-TIC-90067A | H2.FUR.E-1371.RADIANT.TEMP_CTRL | ºC | PV evet; SP/OP teyitsiz |
| 20-TIC-90067B | H2.FUR.E-1371.RADIANT.TEMP_CTRL | ºC | PV evet; SP/OP teyitsiz |
| 20-TI-90068 | H2.FUR.E-1375.FLUE_OUT.TEMP | ºC | evet (çıkarım) |
| 20-TI-90069 | H2.FUR.E-1372.FLUE_OUT.TEMP | ºC | evet (çıkarım) |
| 20-TZI-90070 | H2.REF.E-1371.MIX_IN.TEMP |  | evet (çıkarım) |
| 20-PIC-90071 | H2.FUR.E-1371.RADIANT.PRESS_CTRL | mmH2O | PV evet; SP/OP teyitsiz |
| 20-AI-90072 | H2.FUR.E-1371.FLUE_RAD_OUT.O2 | %vol dry | evet (çıkarım) |
| 20-TZI-90073 | H2.COOL.F-1374.SYNGAS.TEMP |  | evet (çıkarım) |
| 20-FIC-90074 | H2.REF.E-1378.BFW_INJ.FLOW_CTRL | kg/h | PV evet; SP/OP teyitsiz |
| 20-LIC-90075 | H2.COOL.F-1374.LIQ.LEVEL_CTRL | % | PV evet; SP/OP teyitsiz |
| 20-LZI-90076 | H2.COOL.F-1374.LIQ.LEVEL | % | evet (çıkarım) |
| 20-PDIC-90082 | H2.SHIFT.E-1377.QUENCH_W.DP_CTRL | bar | PV evet; SP/OP teyitsiz |
| 20-TI-90083 | H2.PSA.F-1372.OFFGAS.TEMP | ºC | evet (çıkarım) |
| 20-PIC-90084 | H2.PSA.F-1371.FEED.PRESS_CTRL | barg | PV evet; SP/OP teyitsiz |
| 20-PDZI-90085 | H2.SHIFT.E-1377.QUENCH_W.DP | bar | evet (çıkarım) |
| 20-TZI-90086 | H2.FUR.E-1371.RADIANT.TEMP | ºC | evet (çıkarım) |
| 20-PZI-90087A | H2.FUR.E-1371.RADIANT.PRESS | mmH2O | evet |
| 20-PZI-90087B | H2.FUR.E-1371.RADIANT.PRESS | mmH2O | evet |
| 20-PZI-90087C | H2.FUR.E-1371.RADIANT.PRESS | mmH2O | evet |
| 20-PZI-90088 | H2.FUR.BURNER.OFFGAS.PRESS | barg | evet |
| 20-TI-90089 | H2.FUR.E-1375.FLUE_IN.TEMP | ºC | evet (çıkarım) |
| 20-TI-90091 | H2.STM.E-1372.STEAM_OUT.TEMP | ºC | evet (çıkarım) |
| 20-FIC-90092 | H2.STM.E-1372.BFW_IN.FLOW_CTRL | kg/h | PV evet; SP/OP teyitsiz |
| 20-TIC-90097 | H2.STM.E-1379.STEAM_EXP.TEMP_CTRL | ºC | PV evet; SP/OP teyitsiz |
| 20-FZT-90098 | H2.FEED.E-1374.NG_FEED.FLOW | kg/h | evet |
| 20-TI-90170 | H2.PSA.F-1371.FEED.TEMP | ºC | evet (çıkarım) |
| 20-FI-90171 | H2.PSA.F-1371.FEED.FLOW | kg/h | evet |
| 20-PI-90172 | H2.PSA.F-1371.FEED.PRESS | barg | evet |
| 20-PI-90177A | H2.PSA.F-1371A.ADS_OUT.PRESS | barg | evet |
| 20-PI-90177B | H2.PSA.F-1371B.ADS_OUT.PRESS | barg | evet |
| 20-PI-90177C | H2.PSA.F-1371C.ADS_OUT.PRESS | barg | evet |
| 20-PI-90177D | H2.PSA.F-1371D.ADS_OUT.PRESS | barg | evet |
| 20-AI-90178 | H2.PSA.F-1371.H2_PROD.H2_PURITY | % | evet (çıkarım) |
| 20-TI-90179 | H2.PSA.F-1371.H2_PROD.TEMP | ºC | evet (çıkarım) |
| 20-FIC-90180 | H2.PSA.F-1371.H2_PROD.FLOW_CTRL | kg/h | PV evet; SP/OP teyitsiz |
| 20-PIC-90054A | H2.PSA.F-1371.H2_PROD.PRESS_CTRL | barg | PV evet; SP/OP teyitsiz |
| 20-PIC-90054B | H2.PSA.F-1371.H2_PROD.PRESS_CTRL | barg | PV evet; SP/OP teyitsiz |
| 20-FY-90206 | H2.FUR.BURNER.TOTAL_HEAT.HEAT_RELEASE | Gcal/h | HAYIR → hesap servisi |
| 20-FFI-90232A | H2.REF.E-1371.S_C.S_C_RATIO | - | evet |
| 20-FFZI-90232B | H2.REF.E-1371.S_C.S_C_RATIO | - | HAYIR → hesap servisi |
| 20-PIC-90277 | H2.BFW.G-1371.BFW_DIS.PRESS_CTRL | barg | PV evet; SP/OP teyitsiz |
| 20-PDIC-90278 | H2.SHIFT.E-1377.QUENCH_W.DP_CTRL | bar | PV evet; SP/OP teyitsiz |
| 20-PIC-90279 | H2.SHIFT.G-1372.QUENCH_DIS.PRESS_CTRL | barg | PV evet; SP/OP teyitsiz |
| 20-LI-90340 | H2.BFW.DOSING.O2_SCAV.LEVEL | % | evet (çıkarım) |
| 20-LI-90346 | H2.BFW.DOSING.PHOSPHATE.LEVEL | % | evet (çıkarım) |
| 20-TZI-90303A | H2.FEED.C-1371A.NG_SUCT.TEMP | ºC | evet (çıkarım) |
| 20-TZI-90304A | H2.FEED.C-1371A.NG_DIS.TEMP | ºC | evet (çıkarım) |
| 20-PI-90302A | H2.FEED.C-1371A.NG_SUCT.PRESS | barg | evet |
| 20-PIC-90025A | H2.FEED.C-1371.NG_DIS.PRESS_CTRL | barg | PV evet; SP/OP teyitsiz |
| 20-PDI-90300A | H2.FEED.C-1371A.SUCT_FILTER.DP | bar | evet (çıkarım) |
| 20-TZI-90303B | H2.FEED.C-1371B.NG_SUCT.TEMP | ºC | evet (çıkarım) |
| 20-TZI-90304B | H2.FEED.C-1371B.NG_DIS.TEMP | ºC | evet (çıkarım) |
| 20-PI-90302B | H2.FEED.C-1371B.NG_SUCT.PRESS | barg | evet |
| 20-PIC-90025B | H2.FEED.C-1371.NG_DIS.PRESS_CTRL | barg | PV evet; SP/OP teyitsiz |
| 20-PDI-90300B | H2.FEED.C-1371B.SUCT_FILTER.DP | bar | evet (çıkarım) |
| 20-TI-90332 | H2.FEED.C-1371.NG_DIS.TEMP | ºC | evet (çıkarım) |
| 20-TI-90317A | H2.FEED.C-1371A.LUBE.TEMP | ºC | evet (çıkarım) |
| 20-PZI-90316A | H2.FEED.C-1371A.LUBE.PRESS | barg | evet |
| 20-PDI-90318A | H2.FEED.C-1371A.LUBE.DP | bar | evet (çıkarım) |
| 20-TI-90317B | H2.FEED.C-1371B.LUBE.TEMP | ºC | evet (çıkarım) |
| 20-PZI-90316B | H2.FEED.C-1371B.LUBE.PRESS | barg | evet |
| 20-PDI-90318B | H2.FEED.C-1371B.LUBE.DP | bar | evet (çıkarım) |
| 20-LI-90311 | H2.FEED.C-1371.LUBE_TANK.LEVEL | % | evet (çıkarım) |
| 20-VZA-90325A | H2.FEED.C-1371A.MOTOR.VIB | mm/s | evet (çıkarım) |
| 20-VZA-90324A | H2.FEED.C-1371A.COMP.VIB | mm/s | evet (çıkarım) |
| 20-TZI-90326A | H2.FEED.C-1371A.BEARING.TEMP | ºC | evet (çıkarım) |
| 20-TZI-90327A | H2.FEED.C-1371A.BEARING.TEMP | ºC | evet (çıkarım) |
| 20-VZA-90325B | H2.FEED.C-1371B.MOTOR.VIB | mm/s | evet (çıkarım) |
| 20-VZA-90324B | H2.FEED.C-1371B.COMP.VIB | mm/s | evet (çıkarım) |
| 20-TZI-90326B | H2.FEED.C-1371B.BEARING.TEMP | ºC | evet (çıkarım) |
| 20-TZI-90327B | H2.FEED.C-1371B.BEARING.TEMP | ºC | evet (çıkarım) |
| 20-FT-90020 | H2.STM.E-1379.STEAM_EXP.FLOW | kg/h | evet |
| 20-PT-90181 | H2.PSA.F-1371.H2_PROD.PRESS | barg | evet |
| 20-JI-90127 | H2.FUR.C-1372A.MOTOR.POWER | BULUNAMADI | evet (çıkarım) |
| 20-II-90127 | H2.FUR.C-1372A.MOTOR.CURRENT | A? | evet (çıkarım) |
| 20-JI-90132 | H2.FUR.C-1372B.MOTOR.POWER | BULUNAMADI | evet (çıkarım) |
| 20-II-90132 | H2.FUR.C-1372B.MOTOR.CURRENT | A? | evet (çıkarım) |
| 20-HC-90225 | H2.REF.E-1371.LOAD.CAPACITY | % | HAYIR → hesap servisi |
| 20-HC-90226 | H2.REF.E-1371.S_C.SP | mol/mol | HAYIR → hesap servisi |
| 20-FY-90223 | H2.STM.E-1372.STEAM_GEN.FLOW | kg/h | HAYIR → hesap servisi |
| 20-FY-90242 | H2.FUR.BURNER.OFFGAS.HEAT | Gcal/h | HAYIR → hesap servisi |
| 20-FY-90205 | H2.FUR.BURNER.NG_FUEL.HEAT | Gcal/h | HAYIR → hesap servisi |
| FI-13225 (PTA) | H2.PSA.F-1376.H2_PURGE.FLOW | kg/h | evet |
| 20-FY-90192 | H2.PSA.F-1376.H2_PURGE.H2_FLOW | kg/h | HAYIR → hesap servisi |
| 20-HC-90235/90236/90237/90169/90190 | H2.MANUAL.*.HC |  | HAYIR → hesap servisi |
| 20-FY-90232A | H2.REF.E-1371.S_C.RATIO | mol/mol | evet (kullanıcı teyidi) |
| 20-FT-90028B | H2.FUR.BURNER.NG_FUEL.FLOW | kg/h | evet |

#### 3.1.1 HPU tag'leri (P&ID 07651 / 07602 / 01303, 03.12.2026'da eklendi)

Birim, aralık ve alarm değerleri **BULUNAMADI** (Alarm List Rev02'de yoklar). Kompresör paketi P&ID'si `10-` önekini şart koşuyor. Paket vendor'a ait; aynı DCS/OPC'den okunup okunmadığı **BİLİNMİYOR**.

| DCS tag | canonical_id | OPC okunur mu |
|---|---|---|
| 20-PI-76568 | H2.UTIL.BL.NG_IMP.PRESS | evet |
| 20-FI-76569 | H2.UTIL.BL.NG_IMP.FLOW | evet |
| 20-FY-76569 | H2.UTIL.BL.NG_IMP.FLOW_COMP | HAYIR (çıkarım, FY kuralı) → hesap servisi |
| 20-FQ-76569 | H2.UTIL.BL.NG_IMP.TOTAL | BİLİNMİYOR |
| 20-TI-76570 | H2.UTIL.BL.NG_IMP.TEMP | evet (çıkarım) |
| 20-PI-76572 | H2.UTIL.BL.DMW.PRESS | evet |
| 20-TI-76575 | H2.UTIL.BL.DMW.TEMP | evet (çıkarım) |
| 20-PI-76579 | H2.UTIL.BL.CWS.PRESS | evet |
| 20-FI-76580 | H2.UTIL.BL.CWS.FLOW | evet |
| 20-TI-76582 | H2.UTIL.BL.CWS.TEMP | evet (çıkarım) |
| 20-PI-76587 | H2.UTIL.BL.LN2.PRESS | evet |
| 20-FI-76589 | H2.UTIL.BL.LN2.FLOW | evet |
| 20-PIC-76003 | H2.HPU.F-1351.H2_BUF.PRESS_CTRL | PV evet; SP/OP teyitsiz |
| 10-PICA-13330 | H2.HPU.C-1350.SUCT.PRESS_CTRL | BİLİNMİYOR (vendor paketi) |
| 10-FQI-13313 | H2.HPU.C-1350.SUCT.FLOW | BİLİNMİYOR (vendor paketi) |
| 10-TI-13314 | H2.HPU.C-1350.SUCT.TEMP | BİLİNMİYOR (vendor paketi) |
| 10-PIA-13304 | H2.HPU.C-1350.DIS.PRESS | BİLİNMİYOR (vendor paketi) |
| 10-GI-13344 / 10-HS-13344 | H2.HPU.C-1350.DIS.XV_POS / XV_CMD | BİLİNMİYOR (vendor paketi) |
| 10-FIS-13315 / 13316 | H2.HPU.C-1350.N2_PURGE.FLOW_SW_1 / _2 | BİLİNMİYOR (vendor paketi) |
| 10-FIA-13331 | H2.HPU.F-1352.N2_IN.FLOW | BİLİNMİYOR (vendor paketi) |
| 10-LIA-13332 | H2.HPU.F-1352.LIQ.LEVEL | BİLİNMİYOR (vendor paketi) |
| 10-XA-13301A/B, 10-XSA-13302A/B, 10-YA-13303A/B | H2.HPU.C-1350{A,B}.PKG.ALARM / PKG.TRIP / MOTORS.STOPPED | BİLİNMİYOR (vendor paketi) |

Neden önemli:
- **PIC-76003 OP**, PTA'nın H2 talebidir. Kontrol narratifine göre FY-90239 bunu 20.9–75.2 kg/h'e çevirip FIC-90180'in SP'si yapar. OP okunabilirse K25 talep takibinin doğrudan girdisi olur.
- **FT-13313 Coriolis kütlesel debimetredir.** FE-90180 hesap sayfası bulunamadığı için FT-90180k'nın bağımsız Q7 referansı olabilir (K22, K27, K31–K33). Yalnız kararlı rejimde karşılaştırılmalı; F-1351 envanter değişimi aradaki farkı bozar.
- **FT-76569**, ünitenin toplam NG ithalatını ölçer; FT-90027 + FT-90028B ile Q7 eşi olabilir. Arada başka tüketici olmadığı P&ID'den teyit edilmeli (çıkarım).
- CWR hattında DCS göstergesi yok; yalnız lokal TG/PG var. Bu yüzden soğutma suyu ısı yükü DCS'ten hesaplanamaz.

### 3.2 OPC dışı kaynaklar (LIMS, SAHA)

| kaynak | canonical_id | birim | rol |
|---|---|---|---|
| LIMS | H2.LAB.F-1371.H2_PROD.PURITY | % | LAB_PURITY |
| LIMS | H2.LAB.F-1371.H2_PROD.O2 | % (?) | LAB_O2 |
| LIMS | H2.LAB.F-1371.H2_PROD.N2 | % | LAB_N2 |
| LIMS | H2.LAB.F-1371.H2_PROD.CO | % (?) | LAB_CO |
| LIMS | H2.LAB.F-1371.H2_PROD.CO2 | % (?) | LAB_CO2 |
| SAHA kayıt ekranı | H2.FIELD.D-1372.INLET.CH4 | % kuru | FIELD_CH4 |
| SAHA kayıt ekranı | H2.FIELD.D-1372.INLET.O2 | % kuru | FIELD_O2 |
| SAHA kayıt ekranı | H2.FIELD.D-1372.INLET.CO | % kuru | FIELD_CO |
| SAHA kayıt ekranı | H2.FIELD.D-1372.INLET.CO2 | % kuru | FIELD_CO2 |
| SAHA kayıt ekranı | H2.FIELD.D-1372.INLET.H2 | % kuru | FIELD_H2 |
| SAHA kayıt ekranı | H2.FIELD.D-1372.INLET.BALANS | % kuru | FIELD_BALANS |
| SAHA kayıt ekranı | H2.FIELD.F-1374.SYNGAS.CH4 | % kuru | FIELD_CH4 |
| SAHA kayıt ekranı | H2.FIELD.F-1374.SYNGAS.O2 | % kuru | FIELD_O2 |
| SAHA kayıt ekranı | H2.FIELD.F-1374.SYNGAS.CO | % kuru | FIELD_CO |
| SAHA kayıt ekranı | H2.FIELD.F-1374.SYNGAS.CO2 | % kuru | FIELD_CO2 |
| SAHA kayıt ekranı | H2.FIELD.F-1374.SYNGAS.H2 | % kuru | FIELD_H2 |
| SAHA kayıt ekranı | H2.FIELD.F-1374.SYNGAS.BALANS | % kuru | FIELD_BALANS |
| SAHA kayıt ekranı | H2.FIELD.F-1371.FEED.CH4 | % kuru | FIELD_CH4 |
| SAHA kayıt ekranı | H2.FIELD.F-1371.FEED.O2 | % kuru | FIELD_O2 |
| SAHA kayıt ekranı | H2.FIELD.F-1371.FEED.CO | % kuru | FIELD_CO |
| SAHA kayıt ekranı | H2.FIELD.F-1371.FEED.CO2 | % kuru | FIELD_CO2 |
| SAHA kayıt ekranı | H2.FIELD.F-1371.FEED.H2 | % kuru | FIELD_H2 |
| SAHA kayıt ekranı | H2.FIELD.F-1371.FEED.BALANS | % kuru | FIELD_BALANS |
| SAHA kayıt ekranı | H2.FIELD.LOG.Reformer Sıcaklığı |  | FIELD_LOG |
| SAHA kayıt ekranı | H2.FIELD.LOG.HTS Bed Sıcaklığı |  | FIELD_LOG |
| SAHA kayıt ekranı | H2.FIELD.LOG.Doğalgaz Akışı |  | FIELD_LOG |
| SAHA kayıt ekranı | H2.FIELD.LOG.Hidrojen Üretimi |  | FIELD_LOG |
| SAHA kayıt ekranı | H2.FIELD.LOG.İşletme Yükü |  | FIELD_LOG |
| SAHA kayıt ekranı | H2.FIELD.LOG.S/C oranı |  | FIELD_LOG |

## 4. KPI seti (51 KPI: 30 ✅ / 14 🟡 / 7 ❌)

Tam tanım (formül, girdiler, varsayım, eşik, eşik kaynağı): `data/kpi_yetenek.csv`. Pano eşikleri: `dashboard/data/kpi_esik.csv`.

L1 operatör blokları (proses akış sırası): Besleme (K13, K42) → Reformer (K01, K02, K03, K10, K18 metan kaçağı) → Fırın (K07, K08) → Shift (K16, K44, K49 CO kaçağı) → PSA (K23, K24, K25, K26) → Buhar (K36, K39, K41).
Ölçülemeyen (❌): K14, K17, K40, K45, K46, K47, K48 → `data/olcum_boslugu.csv`.

K18/K49 kuralı (panoda): son geçerli SAHA kaydı tasarım vakası değerini aşarsa veya normal vakanın 1.5 katını aşarsa sarı; DQ 80; not "SAHA portatif ölçüm; span gazı doğrulaması bekliyor (tahmini)". Referanslar `dashboard/data/tasarim.csv` (`hts_giris_ch4`, `hts_cikis_co`).

## 5. Alınan kararlar

| # | Karar | Kaynak |
|---|---|---|
| D1 | K02 S/C doğrudan FY-90232A'dan okunur; servis yedek hesabı yalnız Q7 | Kullanıcı, 02.12.2026 |
| D2 | HC elle giriş değerleri (vendor devreye alma analizleri) hiçbir hesapta kullanılmaz; bileşim SAHA'dan, yoksa H&MB'den | Kullanıcı |
| D3 | HTS giriş KPI ölçümü TT-90043 (C1 çelişkisinde kontrol TZ-90036 üzerinden kabul) | Kullanıcı |
| D4 | SAHA "HTS Bed Sıcaklığı" = TZI-90045; "Reformer Sıcaklığı" = TZI-90042A/B/C 2oo3 medyanı | Kullanıcı (doc yorumu) |
| D5 | E-1375A kör coil geçici: tasarım referansı (4 coil, 121 kW) korunur, körleme dönemi olay olarak işaretlenir ve E-1375 eğimine girmez | Kullanıcı |
| D6 | LIMS yalnız H2 ürün (PSA çıkışı) günlük; HTS giriş/separatör/PSA giriş SAHA portatif cihazla | Kullanıcı |
| D7 | Lab GC kondensli numune almıyor → portatif cihaz aylık sertifikalı span gazı + HTS karbon dengesiyle doğrulanır; o zamana kadar HTS dönüşümü ve reformer ATE `tahmini` | Kullanıcı (doc yorumu) |
| D8 | Limit önceliği Alarm Rev02 > OEM > datasheet > işletme talimatı | Kullanıcı (doc yorumu) |
| D9 | K18 metan kaçağı ve K49 CO kaçağı L1'e eklendi | Kullanıcı, 02.12.2026 |
| D10 | İşletme baseline'ı kurulmaz; referans H&MB vakası + alarm limitleri + istatistiksel eğim | Spesifikasyon |
| D11 | Çelişki kararları C1–C8 (O2 düşük sınırı %1.7 kuru; H2 ürün basıncı PT-90054 SP 9/10.5; SP'ler Rev02; tag adı farkları P&ID+alarm listesi esas; LIMS birimi teyide kadar `tahmini`) | Spesifikasyon §Çelişki kaydı |
| D12 | HPU Q7 eşleri L0 KPI'sı olarak eklendi: K50 H2 ürün debisi (FT-90180k ↔ FT-13313), K51 NG ithal dengesi (FT-76569k ↔ FT-90027 + FT-90028B). Mutlak eşik yok, EWMA | Kullanıcı, 03.12.2026 |

## 6. Açık işler

**Veri/erişim (DCS ekibi):**
- [ ] OPC endpoint, namespace, protokol, kimlik doğrulama, node ID eşlemesi
- [ ] Kontrolör SP/OP ve trip sinyallerinin okunabilirliği (K08, K10, K25, K26, K34, K44)
- [ ] TT, LT, AT, JI/II okunabilirliğinin teyidi
- [ ] Historian erişim yolu ve agregasyon fonksiyonları

**Doküman:**
- [ ] Akış elemanı hesap sayfaları: FE-90171, 90180, 90064, 90019, 90027, 90020
- [x] HPU P&ID'leri işlendi (03.12.2026): 29 tag `extraction/hpu_v1.py` → sözlük (§3.1.1). Eşleştirme sayfa görüntüsünden yapıldı; pdftotext harf ve numaraları ayırıyor
- [ ] HPU tag'lerinin birim/aralık/alarm değerleri (Alarm List Rev02'de yok): HPU alarm listesi veya enstrüman indeksi gerekiyor
- [ ] C-1350 vendor paketi sinyallerinin (10- önek) DCS/OPC'ye gelip gelmediği; PIC-76003 OP okunabilirliği
- [ ] B.L. ile FT-90027/FT-90028B arasında başka NG tüketicisi var mı (FT-76569 Q7 eşi için)
- [ ] Catalyst DS/SDS PDF'lerinden metin çıkmadı (taranmış) — OCR gerekiyor

**Laboratuvar / saha:**
- [ ] LIMS O2/CO/CO2 birimi (% görünüyor, spesifikasyon bandı ppm'e uyuyor; 26.11 numunesinde O2 0.044)
- [ ] SAHA kayıt ekranına veri erişim yolu (veritabanı görünümü veya dışa aktarım); ekran görüntüsünde kesik kalan separatör H2/balans sütunları
- [ ] Portatif analizörün aylık span gazı kontrolü (H2/CO/CO2/CH4/N2) ve SAHA'ya kaydı
- [ ] NG ve PSA offgas için haftalık LIMS numunesi tanımı

**Yazılım (Claude Code için sıradaki işler):**
- [ ] Hesap servisi (OPC + historian + LIMS + SAHA → KPI/DQ/olay tablosu). Panodaki `dash.calc` blokları (`saha_kpi`, `lims_kontrol`, `sim_durum`, `sim_teshis`) referans uygulamadır; aynı sonucu vermesi `tests/calc_test.js` ile karşılaştırılabilir
- [ ] Panonun kurum içi sunucuda çalışacak sürümü (bkz. §7 runtime bağımlılığı)
- [ ] LLM entegrasyonu: `docs/H2_LLM_prompt_v1.txt` şablonuna KPI özeti/olay/DQ JSON'u doldurup kurum içi modele gönderme; JSON şema doğrulaması

## 7. Pano hakkında bilinmesi gerekenler

- Yayındaki pano: Claude Data artifact, https://claude.ai/artifact/2bz3maGYGU5WwTLPh4EHKS — `files/index.html` v2 (kullanıcı 02.12.2026 17:28'de kaydetti; "premium katman" arayüzü dahil). **Şu an simülasyon verisi gösteriyor** (`sim_kpi`, `sim_olay`).
- `dashboard/index.html` bu sürümün kopyasıdır. **Bağımsız çalışmaz**: Claude Data runtime'ına bağlı — `dash.calc(id,{inputs,fn})`, `dash.draw(id, el=>…)`, `dash.data(id)`, `data-source` / `data-field` / `data-where` öznitelikleri ve `--cds-*`, `--color-*` CSS token'ları runtime'dan gelir. Kurum içi sürüm için ya bu API'yi taklit eden küçük bir shim yazılmalı ya da hesaplar servise, çizim ayrı bir ön yüze taşınmalı.
- Grafik kütüphanesi: d3 v7.
- Veri setleri (`dashboard/data/`): `saha`, `lims`, `tasarim`, `kpi`, `kpi_esik`, `sim_kpi`, `sim_olay`. CSV'ler **LF** satır sonlu olmalı (CRLF, alan adlarını ve `dq` sayısını bozuyor — yaşandı).
- K50 ve K51 `kpi.csv` / `kpi_esik.csv`'de tanımlı ama simülasyonda serileri yok; `sim_durum` yalnız serisi olan KPI'ları işlediği için panoda görünmezler. Hesap servisi yazılınca dolarlar.
- Simülasyon senaryosu (`simulation/gen.py`, seed 20261202, 30 gün saatlik, bitiş 2026-12-02 14:00): K04 yavaş artış; K10 542 °C (SP 550); K41 tank seviyesi 33'e iniyor; K12 son 6 saat flatline (DQ 40 → gri); 20.11 H2 ürün vent olayı; 31.10'dan beri E-1375A körleme modu.

## 8. Kullanılan kütüphaneler ve araçlar

| Kullanım | Araç |
|---|---|
| PDF → metin | poppler-utils `pdftotext -layout` (`source_txt/` bu çıktıdır), görsel kontrol için `pdftoppm` |
| Çıkarım scriptleri | Python 3 stdlib (`json`, `re`, `glob`, `os`) |
| Excel sözlük | `openpyxl` |
| Simülatör | Python 3 stdlib (`random`, `math`, `csv`, `datetime`) |
| Pano | d3 v7 + Claude Data runtime |
| Hesap testi | Node.js (yalnız stdlib) |
| Spesifikasyon | Claude Docs |

Hesap servisi ve OPC istemcisi için kütüphane **seçilmedi**. Öneri (karar değil): OPC UA ise `asyncua`, DA ise kurum DCS'inin sunduğu gateway; zaman serisi için `pandas`. Seçim §3'teki bilinmeyenler netleşince yapılmalı.

## 9. Dosya haritası

```
CLAUDE.md                     bu dosya
docs/
  manifest.md                 işlenen dokümanlar, kullanıcı kararları, bekleyen girdiler
  H2_takip_panosu_v1.xlsx     Tag_Sozlugu (196), KPI_Yetenek (51), Olcum_Boslugu (12)
  H2_LLM_prompt_v1.txt        SYSTEM/USER şablonu, 11 teşhis kuralı, plant_config YAML, 3 görev
data/
  tags.csv, kpi_yetenek.csv, olcum_boslugu.csv   xlsx sayfalarının CSV kopyası
extraction/                   PDF metninden sözlük üreten scriptler
  parse_alarm.py → output/alarms.json   (alarm listesi, sütun konumu ile ayrıştırma)
  hmb.py         → output/hmb.json      (H&MB 4 vaka)
  tags.py        → output/alltags.json  (P&ID + diğer dokümanlardaki tag'ler)
  kpi_v1.py                             (KPI listesi K ve ölçüm boşluğu G; build_v1 içinden exec edilir)
  hpu_v1.py                             (HPU P&ID tag satırları, görüntüden doğrulanmış; build_v1 içinden exec edilir)
  build_v1.py    → ../docs/H2_takip_panosu_v1.xlsx
  export_csv.py  → ../data/*.csv        (xlsx sayfalarından, LF)
source_pdf/                   claude.ai "Hydrogen Plant" projesindeki 18 orijinal PDF (03.12.2026 itibarıyla)
source_txt/                   proje PDF'lerinin pdftotext çıktıları
dashboard/
  index.html                  yayındaki pano (v2) kopyası
  data/*.csv                  pano veri setleri
simulation/gen.py             sim_kpi.csv + sim_olay.csv üretir (dashboard/data/'ya yazar)
tests/calc_test.js            index.html'deki dash.calc bloklarını CSV'lerle çalıştırır, 6 kontrol
```

## 10. Komutlar

```bash
# Sözlüğü yeniden üret (sıra önemli)
python3 extraction/parse_alarm.py && python3 extraction/hmb.py && python3 extraction/tags.py && python3 extraction/build_v1.py && python3 extraction/export_csv.py
#   başka bir metin klasörü için: H2_TXT_DIR=/yol python3 extraction/...

# Simülasyon verisini yeniden üret (bayt bayt aynı çıkar)
python3 simulation/gen.py            # H2_SIM_OUT=/yol ile başka yere

# Pano hesaplarını test et
node tests/calc_test.js
```

## 11. Bilinen tuzaklar

- Alarm listesinde revizyon bulutu olan hücrelerde iki değer var: **sonuncusu geçerli** (sayfa görüntüsüyle doğrulandı). `parse_alarm.py` bunu uygular.
- FY-90232A satırı ilk xlsx'te yanlışlıkla `OKUNAMIYOR` işaretlenmişti; `build_v1.py` düzeltildi (04.12.2026), bu repodaki xlsx/CSV düzeltilmiş sürümdür.
- SAHA 11.11.2026 HTS giriş kaydının toplamı %89.9 (H2 63.56) → Q9 ile reddedilir; muhtemelen H2 yanlış girilmiş.
- SAHA HTS giriş CO/CO2 ≈ 2.1, H&MB normal vakada ≈ 1.0 (C8). Span gazı kontrolüne kadar HTS dönüşümü ve reformer ATE `tahmini`.
- Spesifikasyonun tam metni Claude Docs'ta: https://claude.ai/artifact/P1ysMTxY739Uxd7RVfNgq1 (Export menüsünden Markdown alınabilir). Bu CLAUDE.md onun özetini ve kararlarını taşır.
