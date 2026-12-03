#!/usr/bin/env python3
"""
Does adding xenon to the P2 wedge gas pay off?  Analytic estimate, no Geant4.

Two numbers per mixture, both relative to the Ar/iC4H10 95/5 baseline:
  * signal gain  -- mean ionization electrons a ~119 MeV electron leaves in the
                    3 mm drift gap (and the zero-cluster floor)
  * background   -- photon interactions in the drift gas for 10-150 keV photons,
                    and the total photon-induced hit rate at 60 keV, scaled from
                    our own Geant4 run (walls fixed, gas part scaled)

Data
  n_p, n_tot, dE/dx : PDG 2024 Table 35.5 (as in SIM_CAMPAIGN_PLAN.md s1);
                      Xe: n_p 41 /cm, n_tot 312 /cm, dE/dx 6.76 keV/cm.
  mu/rho            : NIST XrayMassCoef element tables (Hubbell & Seltzer),
                      fetched 2026-12-03, transcribed below.  Isobutane built
                      from C and H by mass (C 0.827, H 0.173).
  Stack             : docs/P2_MODEL.md -- 4 mm front gas + 1 mm cathode gas sit
                      in front of the drift gap and are filled with the same gas.
                      Mylar foils (64 um) absorb < 3 % even at 10 keV: ignored.
  Wall floor @60 keV: Geant4, SIM_CAMPAIGN_PLAN.md s1.1 -- mesh 2.10e-3,
                      PCB Cu 1.03e-3, drift gas 3.10e-4 (Ar/Iso 95/5).

Usage: python3 xenon_study/xenon_estimate.py
"""
import math

GAP_CM = 0.30                 # drift gap
UPSTREAM_GAS_CM = 0.50        # front gas 4 mm + cathode gas 1 mm
T, P, R = 293.15, 101325.0, 8.314462
MOLAR_VOL_CM3 = R * T / P * 1e6     # 24 055 cm3/mol (ideal gas, 20 C)

GAS = {   # M [g/mol], n_p [/cm], n_tot [/cm], dE/dx [keV/cm]
    "Ar":     dict(M=39.948,  np=25, nt=97,  dedx=2.53),
    "Xe":     dict(M=131.293, np=41, nt=312, dedx=6.76),
    "Ne":     dict(M=20.180,  np=13, nt=40,  dedx=1.45),
    "iC4H10": dict(M=58.12,   np=90, nt=220, dedx=5.67),
}

ENERGIES = [10, 15, 20, 30, 40, 50, 60, 80, 100, 150]    # keV
MU = {    # NIST mu/rho [cm2/g], total with coherent
    "Ar": [63.16, 19.83, 8.629, 2.697, 1.228, .7012, .4664, .2760, .2043, .1427],
    "Xe": [169.0, 57.43, 26.52, 8.93, 22.7, 12.72, 7.825, 3.633, 2.011, .7202],
    "Ne": [11.97, 3.613, 1.606, .5923, .3473, .2579, .2161, .1781, .1600, .1370],
    "iC4H10": [2.029, .733, .429, .274, .232, .213, .201, .187, .176, .157],
}
MU = {c: dict(zip(ENERGIES, v)) for c, v in MU.items()}

MIXES = [   # name, {component: volume fraction}
    ("Ar/Iso 95/5 (baseline)", {"Ar": .95, "iC4H10": .05}),
    ("Ar/Xe/Iso 90/5/5",       {"Ar": .90, "Xe": .05, "iC4H10": .05}),
    ("Ar/Xe/Iso 85/10/5",      {"Ar": .85, "Xe": .10, "iC4H10": .05}),
    ("Ar/Xe/Iso 75/20/5",      {"Ar": .75, "Xe": .20, "iC4H10": .05}),
    ("Ar/Xe/Iso 45/50/5",      {"Ar": .45, "Xe": .50, "iC4H10": .05}),
    ("Xe/Iso 95/5",            {"Xe": .95, "iC4H10": .05}),
    ("Ne/Iso 95/5 (ref.)",     {"Ne": .95, "iC4H10": .05}),
]

WALL_60, GAS_60_ARISO = 2.10e-3 + 1.03e-3, 3.10e-4


def rho(c):
    return GAS[c]["M"] / MOLAR_VOL_CM3


def mix_sum(mix, key):
    return sum(f * GAS[c][key] for c, f in mix.items())


def mu_lin(mix, e):
    return sum(f * rho(c) * MU[c][e] for c, f in mix.items())


def p_drift(mix, e):
    """P(photon reaches the drift gap and interacts there), normal incidence."""
    m = mu_lin(mix, e)
    return math.exp(-m * UPSTREAM_GAS_CM) * (1.0 - math.exp(-m * GAP_CM))


def main():
    base = MIXES[0][1]
    w = 26

    print("=" * 100)
    print("A. SIGNAL: ionization by a MIP-like electron in the 3 mm drift gap (normal incidence)")
    print("=" * 100)
    print(f"{'mixture':<{w}}{'n_p/cm':>8}{'clusters':>10}{'P0':>10}"
          f"{'e- total':>10}{'gain x':>8}{'dE [keV]':>10}{'~dV mesh':>10}")
    nt0 = mix_sum(base, "nt") * GAP_CM
    for name, mix in MIXES:
        ncl = mix_sum(mix, "np") * GAP_CM
        nt = mix_sum(mix, "nt") * GAP_CM
        g = nt / nt0
        print(f"{name:<{w}}{ncl / GAP_CM:8.1f}{ncl:10.1f}{math.exp(-ncl):10.1e}"
              f"{nt:10.1f}{g:8.2f}{mix_sum(mix, 'dedx') * GAP_CM:10.2f}"
              f"{60.0 * math.log10(g):+9.0f} V")
    print("  'gain x'   = mean signal charge relative to Ar/Iso = the effective gain factor.")
    print("  '~dV mesh' = mesh-voltage change giving the same factor (assumes gain x10 per 60 V).")

    print()
    print("=" * 100)
    print("B. BACKGROUND: P(photon interacts in the 3 mm drift gas), after the 5 mm of gas in front")
    print("=" * 100)
    print(f"{'mixture':<{w}}" + "".join(f"{e:>7}k" for e in ENERGIES))
    for name, mix in MIXES:
        print(f"{name:<{w}}" + "".join(f"{p_drift(mix, e):8.1e}" for e in ENERGIES))
    print("\n  Same, relative to the baseline:")
    print(f"{'mixture':<{w}}" + "".join(f"{e:>7}k" for e in ENERGIES))
    for name, mix in MIXES:
        print(f"{name:<{w}}" + "".join(f"{p_drift(mix, e) / p_drift(base, e):8.2f}"
                                       for e in ENERGIES))

    print()
    print("=" * 100)
    print("C. NET at 60 keV: all photon-induced hits (walls from Geant4, gas scaled), vs gain")
    print("=" * 100)
    print(f"{'mixture':<{w}}{'hits/photon':>12}{'bkg x':>8}{'gain x':>8}")
    for name, mix in MIXES:
        hits = WALL_60 + GAS_60_ARISO * p_drift(mix, 60) / p_drift(base, 60)
        b = hits / (WALL_60 + GAS_60_ARISO)
        g = mix_sum(mix, "nt") / mix_sum(base, "nt")
        print(f"{name:<{w}}{hits:12.2e}{b:8.2f}{g:8.2f}")
    print("  Walls dominate at 60 keV only.  Below ~35 keV the gas is a larger share of the hits,")
    print("  so 'bkg x' approaches the gas ratio of table B (e.g. ~2x at 20 keV for 10 % Xe).")

    print()
    print("Deposit size: a gas photoabsorption leaves ~E (10-30 keV), or E - 29.8 keV when the")
    print("Xe K x-ray escapes (attenuation length ~20 cm in pure Xe).  A MIP leaves ~0.8-2 keV in")
    print("3 mm, so these are 10-40x MIP and an upper charge cut can remove them.  They still")
    print("cost pad occupancy and readout bandwidth.")


if __name__ == "__main__":
    main()
