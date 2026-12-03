# H2 Ünitesi (X-1370) — utility-takip-panosu çalıştırma kaydı

Son üretim: 2026-12-02 · Sürüm v1.1
Çıktılar: "H2 Ünitesi (X-1370) — Utility Takip Panosu Spesifikasyonu" (Docs, https://claude.ai/artifact/P1ysMTxY739Uxd7RVfNgq1), H2_takip_panosu_v1.xlsx, H2_LLM_prompt_v1.txt, takip panosu (Data, https://claude.ai/artifact/2bz3maGYGU5WwTLPh4EHKS; DCS simülasyonu yayında)

## İşlenen dokümanlar
| Dosya | No / Rev | Tarih |
|---|---|---|
| Alarm List and Setpoints.pdf | A3-33208-PRO-028 Rev02 | 20.10.2026 |
| Safeguarding Narrative.pdf | V-103002100-X-1370-0016 Rev03 | 20.10.2026 |
| Cause and Effect.pdf | A3-33208-PRO-020 Rev04 | 19.10.2026 |
| PID.pdf | A3-33208-PRO-022 Rev07 | 2024-12-10 / sh.7 2026-10-16 |
| H2 UNIT CONTROL NARRATIVES.pdf | A4-33208-PRO-025 Rev00 | 30.11.2022 |
| OPERATION AND MAINTENANCE MANUAL FOR H2 UNIT.pdf | A4-33208-PRO-018 Rev00 | 30.11.2022 |
| H2 UNIT STARTUP NARRATIVE.pdf | A4-33208-PRO-024 Rev00 | 15.12.2022 |
| FLOW DIAGRAMS WITH HEAT AND MATERIAL BALANCE.pdf | A4-33208-PRO-027 Rev C | 04.04.2022 |
| Operation Manual V1033002100F1371A0016.pdf | V-3320802010-0033 Rev D | 19.05.2022 |
| Superheater Datasheet E-1375 | A4-33208-PRO-007 Rev B | 13.03.2023 |
| V-1033002100-E-1374-0001.pdf | A4-33208-PRO-006 Rev B | 04.04.2022 |
| BURNERS API DATASHEET.pdf / PERFORMANCE CURVES.pdf | PRO-017 Rev B / Rev B | 2022 / 2021 |
| CATALYST DATASHEETS / SAFETY DATASHEETS | Rev A | metin çıkmadı |
| Kullanıcı ekran görüntüleri | LIMS Hydrogen numune 153832 (26.11.2026); saha portatif ölçüm kaydı 02–12.11.2026 | — |
| Battery limit HPU PID | 10330-20-120-PI-07651 Rev04 | 14.02.2025 |
| HPU Buffer Tank PID (F-1351) | 10330-20-120-PI-07602 Rev02 | 14.02.2025 |
| HPU Compressor Package PID (C-1350A/B, F-1352; 10- önek) | 10330-20-120-PI-01303 Rev04 | — |
| C-1350A/B IO LIST (Sundyne, H2 kompresör) | V-1033005041-C-1350A-0008 Rev E | 22.07.2022 |
| C-1350A/B PERFORMANCE CURVES (9H-338-235) | V-1033005041-C-1350A-0023 Rev A | — |

### HPU P&ID işleme notu (03.12.2026)
- 29 DCS tag'i sözlüğe eklendi (`extraction/hpu_v1.py`). pdftotext enstrüman harfini ve numarasını ayrı satırlara düşürdüğü için eşleştirme 300–500 dpi sayfa görüntüsünden yapıldı.
- Sözlüğe alınmayan saha göstergeleri: BL'de PG-76567, 76571, 76577, 76578, 76583, 76586 ve TG-76574, 76576, 76581, 76584, 76585; buffer tankta PI-76003A ve PSV-76004A/B (set 12 barg); kompresör paketinde FO-13312, PI-13305, 13308, 13333 ve PSE/PSV-13306 (set 12 barg).
- F-1351 tasarım: ID×T/T 3.9 × 7.7 m; dizayn 12 barg / 80 °C; işletme 8.8 barg / 40 °C.
- Bu tag'lerin hiçbiri Alarm List Rev02'de yok; birim, aralık ve alarm değerleri BULUNAMADI.

### C-1350 OEM işleme notu (03.12.2026)
- IO listesinin analog ve ayrık sinyalleri A (133xx) ve B (135xx) için sözlüğe alındı; OEM birim, aralık, H/L ve HH/LL değerleriyle. SYSTEM=DCS okunur (çıkarım), ESD/MMS teyitsiz.
- IO listesindeki yazım hataları: B kompresöründe "10-TT-13576B", "10-PZT-135675C"; B için de "E-1363A" yazılı. Not sütununa işlendi.
- Çelişki C9: P&ID 01303 "13301 B…/YA both motors stopped" ↔ IO listesi 13501…/YA running. IO listesi esas.
- Performans eğrisi 3 noktası `data/c1350_egri.csv`.
- P&ID A3-33208-PRO-022 sayfa 4, 5, 6, 10, 13'teki motor JI/II numaraları sayfa görüntüsünden okundu (`extraction/elec_v1.py`).

## Kullanıcı kararları (03.12.2026)
- B.L. ile FT-90027/FT-90028B arasında başka NG tüketicisi yok → K51 doğrulanmış (D13).
- Ekipman elektrik tüketimi SCADA'dan kurum sunucusuna geliyor; tag yer tutucuları ve pano kurgusu eklendi, besleme yolu sonra (D14).
- Eşanjör/fırın ΔT KPI'ları L1'de mevcut bloklara dağıtıldı; HPU bloğu eklendi (D15).
- FT-76002 tesise giren demin suyunu sayar; özgül demin K54 L3 Enerji grubunda (D16).

## Kullanıcı kararları (02.12.2026)
- OPC: FT/PT/FI ham sinyaller okunuyor. FY hesap bloklarından yalnızca FY-90232A (S/C) okunuyor; K02 doğrudan bu tag'den. Diğer FY blokları, HC elle giriş blokları ve PSA adım durumu okunmuyor.
- HC değerleri devreye alma vendor analizleri → kullanılmaz.
- HTS giriş KPI ölçümü TT-90043. SAHA "HTS Bed" = TZI-90045; "Reformer" = TZI-90042A/B/C 2oo3 medyanı.
- E-1375A kör coil geçici → tasarım referansı korunur, körleme dönemi bayrakla ayrılır.
- LIMS: yalnız H2 ürün (PSA çıkışı) günlük. HTS giriş / separatör / PSA giriş bileşimi saha portatif cihazla (SAHA kaynağı).
- Lab GC kondensli numune almıyor → portatif analizör aylık span gazı + HTS karbon dengesiyle doğrulanır.
- Limit önceliği: alarm listesi Rev02 > OEM > datasheet > işletme talimatı.
- Methane slip (K18, HTS giriş kuru CH4) ve CO slip (K49, separatör çıkış kuru CO) L1'e eklendi.

## Yetenek matrisi özeti
61 KPI: 37 ✅ / 17 🟡 / 7 ❌ — K50 ve K51 (HPU Q7 debi eşleri) ve K52–K61 (enerji, C-1350, ΔT performansı) 03.12.2026'da eklendi; ölçülemeyen: K14, K17, K40, K45, K46, K47, K48

## Fark tespiti için bekleyen girdiler
Tag/I-O listesi; akış elemanı hesap sayfaları (FE-90171/90180/90064/90019/90027/90020); LIMS parametre listesi ve birim teyidi; SAHA veri erişim yolu; OPC SP/OP ve trip sinyali okunabilirliği.
