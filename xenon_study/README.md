# Would xenon in the gas help? Quick analytic study (2026-12-03)

**Question.** Adding xenon to the drift gas gives more primary ionization per
signal electron, which acts like extra gain. Is that worth it, given that xenon
also absorbs the 10–100 keV photon background much more strongly than argon?

**Answer: no, it is not worth pursuing.** For every xenon fraction, the photon
background grows faster than the signal does. The extra signal can also be had
for free with a few volts more on the mesh.

Run: `python3 xenon_study/xenon_estimate.py` (no dependencies, about 1 s). The
assumptions and data sources are in the header of the script.

## Signal: how much "gain" does xenon give?

A ~119 MeV electron is a MIP. In the 3 mm drift gap it leaves the mean number of
ionization electrons from PDG Table 35.5. We take the signal gain as the ratio of
that number to the Ar/Iso 95/5 baseline.

| mixture | e⁻ in 3 mm | gain × | same gain from mesh HV | zero-cluster P₀ |
|---|---|---|---|---|
| Ar/Iso 95/5 (baseline) | 31 | 1.00 | — | 2×10⁻⁴ |
| Ar/Xe/Iso 90/5/5 | 34 | 1.10 | ~+3 V | 2×10⁻⁴ |
| Ar/Xe/Iso 85/10/5 | 37 | 1.21 | ~+5 V | 1×10⁻⁴ |
| Ar/Xe/Iso 75/20/5 | 44 | 1.42 | ~+9 V | 8×10⁻⁵ |
| Xe/Iso 95/5 | 92 | 2.98 | ~+28 V | 2×10⁻⁶ |

The HV column assumes the Micromegas gain rises ×10 per ~60 V near the operating
point. That is a typical value, not a measured one for P2. The zero-cluster floor
is already 2×10⁻⁴ in argon, so xenon cannot improve the efficiency by more than
that. Any real efficiency gain comes from moving the Landau distribution further
above threshold, and that is exactly what a higher mesh voltage also does.

## Background: how many more photons interact?

Table B of the script gives the probability that a photon interacts in the 3 mm
drift gas, after crossing the 5 mm of the same gas in front of the drift cathode.
Relative to the baseline:

| mixture | 10 keV | 20 keV | 30 keV | 40 keV | 60 keV | 100 keV |
|---|---|---|---|---|---|---|
| Ar/Xe/Iso 90/5/5 | 1.4 | 1.5 | 1.5 | 4.1 | 3.8 | 2.6 |
| Ar/Xe/Iso 85/10/5 | 1.7 | 1.9 | 2.0 | 7.1 | 6.5 | 4.1 |
| Ar/Xe/Iso 75/20/5 | 2.4 | 2.9 | 3.1 | 13 | 12 | 7.2 |
| Xe/Iso 95/5 | 5.3 | 9.3 | 11 | 56 | 52 | 30 |

The jump between 30 and 40 keV is the xenon K-edge at 34.6 keV. Above it, xenon
absorbs per atom ~50 times more than argon.

Not every photon-induced hit comes from the gas. At 60 keV our Geant4 run found
that 90 % of the hits in Ar/Iso come from photoelectrons out of the mesh and the
pad copper. Those wall hits do not depend on the gas. We therefore keep the walls
fixed and scale only the gas part:

| mixture | photon hits at 60 keV | background × | gain × |
|---|---|---|---|
| Ar/Iso 95/5 | 3.4×10⁻³ | 1.00 | 1.00 |
| Ar/Xe/Iso 90/5/5 | 4.3×10⁻³ | 1.25 | 1.10 |
| Ar/Xe/Iso 85/10/5 | 5.1×10⁻³ | 1.50 | 1.21 |
| Ar/Xe/Iso 75/20/5 | 6.8×10⁻³ | 1.99 | 1.42 |
| Xe/Iso 95/5 | 1.9×10⁻² | 5.6 | 2.98 |

Below ~35 keV the gas is a larger share of all hits, in argon as well. There the
background factor approaches the gas ratio, roughly ×2 at 20 keV for 10 % xenon.

## What this means

- **Gain and background both increase, and the background increases more.** With
  10 % xenon the signal rises by ~20 %. The photon hit rate rises by ~50 % at
  60 keV and by ~90 % at 20 keV. With the design photon/electron ratio of ~10³,
  the photon hits are the budget that matters.
- **The extra gain is cheap to get another way.** +20 % signal is about +5 V on
  the mesh. This only changes if the detector is already spark-limited, and in
  that case it should be shown with a spark-rate measurement first.
- **The extra xenon hits are mostly large deposits.** A photon absorbed in the
  gas leaves 10–30 keV, about 10–40 times a MIP in 3 mm. An upper charge cut can
  therefore remove most of them, unlike the MIP-sized wall photoelectrons. They
  still add pad occupancy, readout bandwidth and dead time, and the cut costs a
  little signal efficiency.
- **Xenon is expensive.** Its price is roughly tens of euros per litre and varies a
  lot. Any useful fraction would need a recirculating gas system.

## Not covered

- How xenon changes the avalanche itself (Townsend coefficient, quenching,
  spark limit). Magboltz through Garfield (`stage_b/`) can compute this if the
  idea is ever revived.
- Drift velocity and time resolution in xenon mixtures.
- The real incident photon spectrum (`docs/NEEDED_INPUTS.md`). A soft spectrum
  below 35 keV makes xenon look less bad (×1.5–2 for 10 %). A spectrum above the
  K-edge makes it look worse (×4–7 in the gas).
- A Geant4 check. A run with `Ar/Xe/Iso 85/10/5` at 20 and 60 keV, next to the
  existing Ar/Iso runs, would confirm the table above in about an hour on lxplus.
  This needs a new gas entry in `src/DetectorConstruction.cc`.
