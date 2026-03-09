# Astronomical Datasets for Testing Dimensional Pressure-Release Cosmology

## Overview
This document catalogs every publicly available astronomical dataset relevant to testing the predictions of our dual-mechanism framework. For each dataset, we identify: what it measures, how it connects to our predictions, access information, and analysis feasibility.

---

## 1. Dark Energy Equation of State w(z) — Prediction 1

### DESI BAO (Dark Energy Spectroscopic Instrument)
- **What:** Baryon acoustic oscillation measurements from millions of galaxy spectra
- **Redshift range:** 0.1 < z < 3.5
- **Relevance:** Direct measurement of w(z) — our primary testable prediction
- **Status:** First results released April 2024. Shows tentative w₀ ≈ -0.82, wₐ ≈ -0.75 (w ≠ -1 at ~2σ)
- **Access:** Public data releases at [data.desi.lbl.gov](https://data.desi.lbl.gov)
- **Analysis needed:** Fit our dimensional pressure w(z) function against DESI BAO distance measurements
- **Feasibility:** HIGH — public data, standard analysis tools (CosmoMC, Cobaya)

### Pantheon+ Supernova Catalog
- **What:** 1701 Type Ia supernovae light curves — standardizable candles for distance measurement
- **Redshift range:** 0.001 < z < 2.26
- **Relevance:** Independent measurement of expansion history H(z) and dark energy w(z)
- **Access:** [github.com/PantheonPlusSH0ES](https://github.com/PantheonPlusSH0ES/DataRelease)
- **Analysis needed:** Fit our w(z) model to distance modulus–redshift relation
- **Feasibility:** HIGH — public data, well-documented analysis pipeline

### Euclid Survey (ESA)
- **What:** Weak gravitational lensing + galaxy clustering over 15,000 deg²
- **Redshift range:** 0 < z < 2
- **Relevance:** Will measure w(z) with ~1% precision — enough to detect our predicted deviation from w = -1
- **Status:** Launched July 2023. First cosmology results expected 2025–2026
- **Access:** Future public releases at [sci.esa.int/euclid](https://sci.esa.int/euclid)
- **Feasibility:** FUTURE — must wait for data releases

### Vera C. Rubin Observatory / LSST
- **What:** 20 billion galaxies, millions of supernovae over 10 years
- **Redshift range:** 0 < z < 3+
- **Relevance:** Photometric dark energy measurements with massive statistical power
- **Status:** First light 2025, full survey 2026–2036
- **Access:** Future releases at [rubinobservatory.org](https://rubinobservatory.org)
- **Feasibility:** FUTURE — transformative statistical power when available

---

## 2. Dark Flow / Expansion Anisotropy — Prediction 2

### Planck CMB Full Mission Data
- **What:** Full-sky cosmic microwave background temperature + polarization maps
- **Relevance:** Contains the kinetic Sunyaev-Zel'dovich signal used to detect/constrain dark flow
- **Access:** [pla.esac.esa.int](https://pla.esac.esa.int/) — Planck Legacy Archive
- **Analysis needed:** Reconstruct Kashlinsky's dark flow analysis with our external field model as alternative hypothesis
- **Feasibility:** MEDIUM — requires specialized kSZ analysis pipeline, but data is public

### SDSS Spectroscopic Galaxy Catalog (DR17)
- **What:** Spectra of 4+ million galaxies — largest spectroscopic survey pre-DESI
- **Redshift range:** 0 < z < 0.7 (main sample), 0.4 < z < 2.5 (QSOs)
- **Relevance:** Large-scale bulk flow measurements — directional expansion analysis
- **Access:** [skyserver.sdss.org](https://skyserver.sdss.org/)
- **Analysis needed:** Measure bulk flows in different directions, test for anisotropy
- **Feasibility:** HIGH — well-studied dataset with existing analysis tools

### 2MRS (2MASS Redshift Survey)
- **What:** Redshifts of 45,000 nearby galaxies over nearly the full sky
- **Relevance:** Local bulk flows — is there a preferred direction of motion consistent with dark flow?
- **Access:** [tdc-www.harvard.edu/2mrs](https://tdc-www.harvard.edu/2mrs/)
- **Feasibility:** HIGH — small dataset, straightforward analysis

---

## 3. CMB Anomalies — Prediction 3

### Planck 2018 CMB Angular Power Spectrum
- **What:** Temperature and polarization angular power spectra Cₗ
- **Relevance:** Contains the "dip" at ℓ ≈ 20-40 and other anomalies our model needs to explain
- **Access:** Planck Legacy Archive
- **Analysis needed:** Test whether an external tidal field model produces the observed anomaly pattern
- **Feasibility:** MEDIUM — standard spherical harmonic analysis, but hypothesis testing requires careful statistics

### Planck SMICA/NILC/SEVEM/Commander Maps
- **What:** Component-separated CMB maps (foreground-removed)
- **Relevance:** Needed for: Axis of Evil analysis, Cold Spot analysis, hemispherical asymmetry measurement
- **Access:** Planck Legacy Archive — multiple component separation methods available
- **Analysis needed:** Measure alignment of anomaly axes, test for common external cause
- **Feasibility:** MEDIUM — well-established analysis methods exist (published in Schwarz et al. 2016)

### WMAP 9-Year Data
- **What:** Earlier CMB satellite data — predecessor to Planck
- **Relevance:** Independent confirmation of CMB anomalies; original detection of Axis of Evil
- **Access:** [lambda.gsfc.nasa.gov/product/wmap](https://lambda.gsfc.nasa.gov/product/wmap/)
- **Feasibility:** HIGH — extensively analyzed, all tools available

---

## 4. Gravitational Wave Dimension Leakage — Prediction 4

### LIGO/Virgo/KAGRA Gravitational Wave Transient Catalog (GWTC)
- **What:** All detected compact binary mergers (binary black holes, neutron stars)
- **Relevance:** GW luminosity distance vs electromagnetic distance — test for extra-dimensional leakage
- **Status:** GWTC-3 released, O4 run ongoing
- **Access:** [gwosc.org](https://gwosc.org/) — Gravitational Wave Open Science Center
- **Analysis needed:** Compare GW-inferred distance with independent EM distance (for events with counterparts like GW170817)
- **Feasibility:** LOW-MEDIUM — only ~1 event (GW170817) has both GW and EM distance. More multi-messenger events needed

### LISA Pathfinder / Future LISA Data
- **What:** Space-based gravitational wave observatory (millihertz frequencies)
- **Relevance:** Massive black hole mergers at cosmological distances — much better lever arm for extra-dimensional leakage
- **Status:** LISA approved, launch ~2035
- **Feasibility:** FUTURE — but worth formulating predictions now

---

## 5. Cyclic Universe Remnants — Prediction 5

### Planck CMB Maps (for Hawking Point Search)
- **What:** Same data as above, but different analysis
- **Relevance:** Penrose's CCC predicts "Hawking points" — anomalous ring-like hot spots from previous aeon black hole evaporation
- **Analysis needed:** Reproduce and extend Penrose's Hawking point search with dimensional signatures added
- **Access:** Planck Legacy Archive
- **Feasibility:** MEDIUM — methodology exists (Penrose, Gurzadyan & Meissner 2018) but is contested

### CMB-S4 (Future)
- **What:** Next-generation ground-based CMB experiment — 500,000 detectors
- **Status:** Planned for late 2020s — early 2030s
- **Relevance:** Order-of-magnitude more sensitivity for anomaly detection
- **Feasibility:** FUTURE — formulate predictions now for future testing

---

## Analysis Tools & Software

| Tool | Purpose | Language | Access |
|------|---------|----------|--------|
| **CosmoMC / Cobaya** | MCMC cosmological parameter estimation | Fortran/Python | github.com/cmbant/CosmoMC |
| **CLASS / CAMB** | Boltzmann solvers for CMB power spectra | C/Python | class-code.net / camb.info |
| **HEALPix / healpy** | Spherical harmonic analysis of CMB maps | C++/Python | healpix.jpl.nasa.gov |
| **Astropy** | General astronomical data analysis | Python | astropy.org |
| **emcee** | Affine-invariant MCMC sampler | Python | emcee.readthedocs.io |
| **GetDist** | Plotting MCMC posterior distributions | Python | getdist.readthedocs.io |
| **Bilby** | Bayesian inference for GW analysis | Python | lscsoft.docs.ligo.org/bilby |

---

## Recommended Analysis Flow

```
Phase 1 (Now — with existing public data):
  ├── Pantheon+ supernovae → fit our w(z) model → compare against ΛCDM
  ├── DESI 2024 BAO results → check if our w(z) matches DESI hints
  ├── Planck CMB anomaly axes → test for alignment with dark flow direction
  └── SDSS bulk flows → directional expansion anisotropy search

Phase 2 (2025–2027 — with new data releases):
  ├── Euclid Year 1 → precision w(z) fit
  ├── DESI Year 3 → tighter BAO constraints
  ├── Rubin/LSST early SNe → expanded distance ladder
  └── LIGO O4 → more multi-messenger events for GW leakage

Phase 3 (2028+ — decisive tests):
  ├── Euclid + DESI + Rubin combined → w(z) determined to 1%
  ├── LISA → cosmological GW distances
  └── CMB-S4 → definitive anomaly measurements
```
