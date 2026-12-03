// Panodaki dash.calc bloklarını dashboard/index.html'den çıkarır, CSV'lerle çalıştırır.
// Kullanım: node tests/calc_test.js   (repo kökünden)
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(ROOT, 'dashboard/index.html'), 'utf8');

function csv(p) {
  const L = fs.readFileSync(p, 'utf8').replace(/\r/g, '').trim().split('\n');
  const h = L[0].split(',');
  return L.slice(1).map((l) => {
    const v = []; let c = '', q = false;
    for (const ch of l) { if (ch === '"') { q = !q; continue; } if (ch === ',' && !q) { v.push(c); c = ''; } else c += ch; }
    v.push(c);
    const o = {};
    h.forEach((k, i) => { const x = v[i]; o[k] = x === '' || x === undefined ? null : (isFinite(x) ? +x : x); });
    return o;
  });
}

// Yalnızca dash.calc içeren script bloğunu al
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
const calcSrc = scripts.filter((s) => s.includes('dash.calc(')).join('\n');
const C = {};
global.dash = { calc: (id, o) => { C[id] = o; }, draw: () => {}, data: () => ({ status: 'loading' }) };
eval(calcSrc);

const D = {};
for (const f of ['saha', 'lims', 'tasarim', 'kpi', 'kpi_esik', 'sim_kpi', 'sim_olay'])
  D[f] = csv(path.join(ROOT, 'dashboard/data', f + '.csv'));

// Bağımlılık sırasına göre çöz
const pending = Object.keys(C);
while (pending.length) {
  const i = pending.findIndex((id) => C[id].inputs.every((n) => n in D));
  if (i < 0) throw new Error('Çözülemeyen girdi: ' + pending.join(','));
  const id = pending.splice(i, 1)[0];
  D[id] = C[id].fn(...C[id].inputs.map((n) => D[n]));
}

let fail = 0;
const ok = (c, m) => { console.log((c ? 'OK   ' : 'FAIL ') + m); if (!c) fail++; };
const d = D.sim_durum, by = Object.fromEntries(d.map((r) => [r.kpi_id, r]));
console.table(d.map((r) => ({ id: r.kpi_id, kat: r.katman, panel: r.panel, son: r.son, dq: r.dq, durum: r.durum })));
ok(by.K02 && by.K02.durum === 'ok', 'K02 S/C FY-90232A tag değerinden geliyor ve normal');
ok(by.K12 && by.K12.durum === 'grey', 'K12 flatline → gri (DQ < 70)');
ok(by.K18 && by.K49, 'K18 metan kaçağı ve K49 CO kaçağı satırları var');
ok(by.K41 && by.K41.durum !== 'ok', 'K41 tank seviyesi düşüyor → uyarı');
ok(Array.isArray(D.sim_teshis) && D.sim_teshis.length > 0, 'sim_teshis kuralları çalıştı');
ok(D.saha_kpi.every((r) => r.q9 !== undefined), 'saha_kpi Q9 kontrolü her kayıtta');
// v3 (03.12.2026): ΔT performansı, HPU, enerji
ok(['K55', 'K56', 'K57', 'K58', 'K59', 'K60', 'K61'].every((k) => by[k] && by[k].katman === 'L1'), 'K55–K61 L1’de');
ok(['K11', 'K15', 'K37'].every((k) => by[k] && by[k].katman === 'L1'), 'K11, K15, K37 L1’e taşındı');
ok(by.K11.panel === 'Fırın' && by.K56.panel === 'Fırın' && by.K57.panel === 'Besleme' && by.K58.panel === 'Shift' && by.K59.panel === 'Buhar' && by.K60.panel === 'PSA', 'ΔT KPI’ları mevcut bloklara dağıtıldı');
ok(by.K55.panel === 'HPU' && by.K61.panel === 'HPU' && /'HPU'\]/.test(html), 'HPU bloğu tanımlı ve sırada');
ok(by.K60.durum !== 'ok', 'K60 son soğutucu yaklaşımı artıyor → uyarı');
ok(['K52', 'K53', 'K54'].every((k) => by[k] && by[k].katman === 'L3' && by[k].panel === 'Enerji') && /'Enerji'\]/.test(html), 'K52–K54 L3 Enerji grubunda');
ok(/SCADA/.test(by.K52.not) && /SCADA/.test(by.K53.not) && /FT-76002/.test(by.K54.not), 'SCADA / FT-76002 kaynak notu gösteriliyor');
process.exit(fail ? 1 : 0);
