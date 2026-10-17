// Steam methane reforming at the outlet of a catalyst tube, solved at equilibrium.
//   1  CH4 + H2O ⇌ CO + 3 H2    ΔH298 = +206 kJ/mol
//   2  CO + H2O ⇌ CO2 + H2      ΔH298 = −41 kJ/mol
// Equilibrium constants from Xu & Froment (1989), Kp in bar² and bar⁰.
export const K1 = (T) => Math.exp(-26830 / T + 30.114);
export const K2 = (T) => Math.exp(4400 / T - 4.036);

export const PRESSURE = 25; // bar at the tube outlet
export const DH1 = 206;
export const DH2 = -41;

// Moles leaving per mole of CH4 fed, at steam-to-carbon ratio S, outlet temperature t (°C) and pressure p (bar).
export function outlet(t, S, p = PRESSURE) {
  const T = t + 273.15;
  const k1 = K1(T);
  const k2 = K2(T);
  const shift = (x) => {
    // y: extent of the shift for a given extent x of reforming; f falls as y rises.
    let lo = -x + 1e-12, hi = Math.min(x, S - x) - 1e-12;
    for (let i = 0; i < 80; i++) {
      const y = (lo + hi) / 2;
      const f = (y * (3 * x + y)) / ((x - y) * (S - x - y)) - k2;
      if (f > 0) hi = y;
      else lo = y;
    }
    return (lo + hi) / 2;
  };
  let lo = 1e-9, hi = Math.min(1, S) - 1e-9;
  for (let i = 0; i < 80; i++) {
    const x = (lo + hi) / 2;
    const y = shift(x);
    const N = 1 + S + 2 * x;
    const q = (((x - y) * (3 * x + y) ** 3) / ((1 - x) * (S - x - y))) * (p / N) ** 2;
    if (q > k1) hi = x;
    else lo = x;
  }
  const x = (lo + hi) / 2;
  const y = shift(x);
  const mol = { CH4: 1 - x, H2O: S - x - y, CO: x - y, H2: 3 * x + y, CO2: y };
  const dry = mol.CH4 + mol.CO + mol.H2 + mol.CO2;
  return {
    x,
    y,
    mol,
    dry: { CH4: mol.CH4 / dry, CO: mol.CO / dry, H2: mol.H2 / dry, CO2: mol.CO2 / dry },
    conversion: x,
    duty: x * DH1 + y * DH2, // kJ absorbed by the reactions per mol CH4 fed
    h2PerCH4: mol.H2,
  };
}

// Outlet temperature from the share of fuel gas the burners get (0..1): about 700 °C at minimum fire, 950 °C flat out.
export const T_MIN = 700;
export const T_MAX = 950;
export const tempOf = (fire) => T_MIN + (T_MAX - T_MIN) * fire;
