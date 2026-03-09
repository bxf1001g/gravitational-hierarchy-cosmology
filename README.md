# Gravitational Hierarchy Cosmology

## A Self-Boundary Black Hole Shell Theory for Dark Energy and Dark Matter

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.18918764.svg)](https://doi.org/10.5281/zenodo.18918764)

**Author:** Bhanu Chandar Kurella — Axonyx Quantum Pvt Ltd, India  
**Status:** Published Preprint — [Zenodo (DOI: 10.5281/zenodo.18918764)](https://doi.org/10.5281/zenodo.18918764)  
**Paper:** 32 pages, 51 references, 8 testable predictions  
**Transparency:** The author is not a professional physicist. This work was developed with extensive AI assistance (Claude Opus 4.6, Anthropic). All core hypotheses are the author's original ideas. Critique and collaboration are welcomed.

---

## Core Thesis

If every object in the universe orbits something more massive — Moon → Earth → Sun → Milky Way → Great Attractor → Shapley — **where does the hierarchy end?**

Our answer: **it ends where it began.** The universe's own matter, flung outward from the Big Bang, aged at the edges, collapsed into black holes, merged into a shell, and now pulls everything back.

### Model C — The Self-Boundary Black Hole Shell (Central Result)
The universe created its own gravitational boundary. The outermost regions — where expansion velocity was highest and density lowest — cooled first, formed the first stars and black holes, and those edge black holes merged into a massive shell. This shell produces:
- **Dark matter** = the shell's gravitational mass
- **Dark energy** = the geometric effect of the radial density gradient (LTB mechanism)
- **JWST early massive BHs** = the inner surface of the shell (a prediction, not a problem)

**Λ = 0.** No cosmological constant. No unknown particles. No external physics. Just black holes and general relativity.

### Model A — Internal Pressure Release
The Big Bang as a hydraulic-style pressure release. Dimensions emerged sequentially (0D → 1D → 2D → 3D → 4D). Dark energy is the residual pressure.

### Model B — External Gravitational Suction
The universe embedded in a larger spacetime fabric. Superseded by Model C — the "external fabric" is the universe's own collapsed edges.

---

## Testable Predictions

| # | Prediction | Status |
|---|-----------|--------|
| 1 | Time-varying w(z) ≠ −1 following LTB density profile | Consistent with DESI 2024 |
| 2 | Directional anisotropies aligned with bulk flows | Consistent with dark flow observations |
| 3 | Increasingly massive BHs at higher redshifts | **SUPPORTED by JWST** (UHZ1, GHZ2, GS-z14-0) |
| 4 | GW background from shell mergers | Testable with NANOGrav/LISA |
| 5 | Expansion anisotropy in CMB | Consistent with Planck anomalies |
| 6 | QSO luminosity decreasing with redshift | **SUPPORTED** (SDSS r = −0.738) |
| 7 | Radial galaxy-property gradient | Testable with future surveys |
| 8 | BH shell GW spectral signature | Testable with next-gen detectors |

---

## Repository Structure

```
new_theory/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── paper/
│   ├── main.tex                       # Main LaTeX document (32 pages)
│   ├── main.pdf                       # Compiled paper
│   ├── references.bib                 # Bibliography (51 references)
│   └── sections/
│       ├── abstract.tex               # Abstract
│       ├── introduction.tex           # Introduction & motivation
│       ├── model_a_pressure.tex       # Model A: Dimensional pressure release
│       ├── model_b_suction.tex        # Model B: External gravitational suction
│       ├── model_c_self_boundary.tex  # Model C: Self-Boundary BH Shell (central result)
│       ├── unified_framework.tex      # Unified cyclic framework (6 phases)
│       ├── predictions.tex            # 8 testable predictions
│       ├── vedic_parallels.tex        # Cross-cultural cosmological parallels
│       └── discussion.tex             # Discussion, limitations & conclusion
├── analysis/
│   ├── v3_self_boundary.py            # Core Model C analysis
│   └── v3_jwst_edge.py               # SDSS + JWST real-data validation
├── output/                            # Analysis results (plots, reports)
├── data/                              # SDSS DR17 dataset (not in repo)
├── diagrams/                          # Visualization scripts
├── visualizations/                    # Interactive visualizations
└── research/                          # Literature mapping & predictions
```

---

## Key Connections to Established Physics

| This Theory | Established Framework | Key Researchers |
|---|---|---|
| Self-boundary BH shell | Primordial Black Hole dark matter | Carr & Hawking (1974), Bird et al. (2016) |
| Radial density gradient → apparent acceleration | LTB inhomogeneous cosmology | Célérier (2000), García-Bellido & Haugbølle (2008) |
| Cyclic expansion/collapse | Cyclic cosmology, CCC | Steinhardt & Turok (2002), Penrose (2010) |
| Edge-aging mechanism | Structure formation, PBH constraints | Clesse & García-Bellido (2017) |
| Dimensional pressure release | String gas cosmology | Brandenberger & Vafa |
| External gravitational field | Dark Flow observations | Kashlinsky et al. (2008) |
| Multiverse extension | Eternal Inflation | Linde (1986) |

---

## Building & Running

### Paper
```bash
cd paper
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```
Or download the compiled PDF from [Zenodo](https://doi.org/10.5281/zenodo.18918764).

### Analysis
```bash
pip install -r requirements.txt
cd analysis
python v3_self_boundary.py      # Core Model C analysis
python v3_jwst_edge.py          # SDSS + JWST validation
```

### Diagrams
```bash
cd diagrams
python dimensional_emergence.py
python unified_model.py
python cyclic_timeline.py
```

---

## Citation

```bibtex
@misc{kurella2026gravitational,
  title={Gravitational Hierarchy Cosmology: A Self-Boundary Black Hole Shell Theory for Dark Energy and Dark Matter},
  author={Kurella, Bhanu Chandar},
  year={2026},
  doi={10.5281/zenodo.18918764},
  publisher={Zenodo}
}
```

---

## License

This work is licensed under [Creative Commons Attribution 4.0 International (CC-BY 4.0)](https://creativecommons.org/licenses/by/4.0/).  
© 2026 Bhanu Chandar Kurella / Axonyx Quantum Pvt Ltd.
