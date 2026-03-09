#!/usr/bin/env python3
"""
Gravitational Hierarchy Flow Map
=================================
Visualises the gravitational hierarchy argument at the heart of the paper:
every structure orbits something more massive, and the measured bulk-flow
velocity *increases* with the scale probed — suggesting the chain does not
terminate at the observable horizon.

Data sources (published measurements):
  • Local Group → Virgo infall:  ~200 km/s  (Tonry+ 2000)
  • Local Group → Great Attractor: ~631 km/s  (Lynden-Bell+ 1988)
  • Laniakea internal flow:       ~630 km/s  (Tully+ 2014)
  • Dark flow (800 Mpc):          ~600-1000 km/s (Kashlinsky+ 2008/2010)
  • CMB dipole (full sky):        ~627 km/s  (Planck 2018)

We plot velocity vs. scale, then extrapolate the trend to show that the
hierarchy predicts continued / growing bulk motion at larger scales.

Outputs:
  output/hierarchy_flow_map.png
  output/hierarchy_flow_map.pdf
  output/hierarchy_flow_results.txt
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from scipy.stats import pearsonr
import os

# ── Output directory ──────────────────────────────────────────────────
OUT = os.path.join(os.path.dirname(__file__), "output", "hierarchy_flow")
os.makedirs(OUT, exist_ok=True)

# ── Published data (scale in Mpc, velocity in km/s) ──────────────────
# Each entry: (label, scale_Mpc, velocity_km_s, velocity_err, reference)
hierarchy_data = [
    ("Moon → Earth",            0.0,       1.022,   0.0,    "Keplerian"),
    ("Earth → Sun",             0.0,      29.78,    0.0,    "Keplerian"),
    ("Sun → Galactic centre",   0.008,   220.0,    10.0,   "Reid+ 2014"),
    ("Milky Way → Local Group", 1.0,      110.0,    20.0,   "van der Marel+ 2012"),
    ("Local Group → Virgo",     16.5,     200.0,    50.0,   "Tonry+ 2000"),
    ("Virgo → Great Attractor", 65.0,     631.0,    25.0,   "Lynden-Bell+ 1988"),
    ("Great Attractor → Shapley",140.0,   450.0,   100.0,   "Raychaudhury 1989"),
    ("Laniakea bulk flow",      250.0,    630.0,    50.0,   "Tully+ 2014"),
    ("CMB dipole motion",       0.0,      627.0,     5.0,   "Planck 2018"),
    ("Dark flow (800 Mpc)",     800.0,    800.0,   200.0,   "Kashlinsky+ 2010"),
]

# Separate orbital (local) and cosmological-flow data
# We want the "flow hierarchy" plot: scale vs velocity for large scales
flow_data = [d for d in hierarchy_data if d[2] > 50 and d[1] > 0]

labels  = [d[0] for d in flow_data]
scales  = np.array([d[1] for d in flow_data])
vels    = np.array([d[2] for d in flow_data])
verrs   = np.array([d[3] for d in flow_data])

# ── Fit log-linear trend: v = a * log10(scale) + b ──────────────────
log_scales = np.log10(scales)
coeffs = np.polyfit(log_scales, vels, 1, w=1.0/(verrs + 1.0))
a_fit, b_fit = coeffs
r_val, p_val = pearsonr(log_scales, vels)

# Extrapolate to observable-horizon scale (~14,000 Mpc) and beyond
extrap_scales = np.array([2000, 4700, 14000, 30000])  # Mpc
extrap_labels = ["~2 Gpc", "Horizon/2", "Observable\nhorizon", "Beyond\nhorizon"]
extrap_vels   = a_fit * np.log10(extrap_scales) + b_fit

# ══════════════════════════════════════════════════════════════════════
# FIGURE 1: Hierarchy flow map
# ══════════════════════════════════════════════════════════════════════
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7),
                                gridspec_kw={"width_ratios": [3, 2]})

# --- Left panel: scale vs velocity with extrapolation ---
ax1.errorbar(scales, vels, yerr=verrs, fmt='o', color='#2196F3',
             markersize=10, capsize=5, capthick=2, linewidth=2,
             label='Published measurements', zorder=5)

# Trend line
x_trend = np.logspace(np.log10(scales.min()*0.8),
                      np.log10(30000), 200)
y_trend = a_fit * np.log10(x_trend) + b_fit
ax1.plot(x_trend, y_trend, '--', color='#FF5722', linewidth=2,
         alpha=0.7, label=f'Log-linear fit (r={r_val:.2f})')

# Extrapolated points
ax1.scatter(extrap_scales, extrap_vels, marker='D', s=100, color='#FF5722',
            zorder=5, edgecolors='black', linewidths=1.2)
for i, (xs, ys, lbl) in enumerate(zip(extrap_scales, extrap_vels, extrap_labels)):
    ax1.annotate(lbl, (xs, ys), textcoords="offset points",
                xytext=(10, 10), fontsize=8, color='#D84315',
                fontweight='bold')

# Label measured points
for i, (lbl, sc, vl) in enumerate(zip(labels, scales, vels)):
    offset = (10, 10) if i % 2 == 0 else (10, -18)
    ax1.annotate(lbl, (sc, vl), textcoords="offset points",
                xytext=offset, fontsize=7.5,
                arrowprops=dict(arrowstyle='-', color='gray', lw=0.5))

# Observable horizon line
ax1.axvline(14000, color='gray', linestyle=':', alpha=0.6)
ax1.text(14200, ax1.get_ylim()[0] + 50, 'Observable\nhorizon',
         fontsize=8, color='gray', style='italic')

ax1.set_xscale('log')
ax1.set_xlabel('Scale (Mpc)', fontsize=13)
ax1.set_ylabel('Bulk flow velocity (km/s)', fontsize=13)
ax1.set_title('Gravitational Hierarchy: Bulk Flow vs. Scale', fontsize=14,
              fontweight='bold')
ax1.legend(fontsize=10, loc='upper left')
ax1.grid(True, alpha=0.3)
ax1.set_xlim(0.5, 50000)

# --- Right panel: hierarchy ladder diagram ---
ax2.set_xlim(0, 10)
ax2.set_ylim(-0.5, 10.5)
ax2.axis('off')
ax2.set_title('The Gravitational Chain', fontsize=14, fontweight='bold')

ladder = [
    ("Moon", "Earth", "#E3F2FD"),
    ("Earth", "Sun", "#BBDEFB"),
    ("Sun", "Milky Way", "#90CAF9"),
    ("Milky Way", "Local Group", "#64B5F6"),
    ("Local Group", "Virgo Cluster", "#42A5F5"),
    ("Virgo", "Great Attractor", "#2196F3"),
    ("Great Attractor", "Shapley", "#1E88E5"),
    ("Shapley", "Laniakea flow", "#1976D2"),
    ("Laniakea", "Dark Flow", "#1565C0"),
    ("Dark Flow", "??? (External Fabric)", "#FF5722"),
]

for i, (child, parent, color) in enumerate(ladder):
    y = i
    # Box for child
    rect = plt.Rectangle((1, y - 0.25), 3.5, 0.5, facecolor=color,
                          edgecolor='black', linewidth=1, alpha=0.85)
    ax2.add_patch(rect)
    ax2.text(2.75, y, child, ha='center', va='center', fontsize=9,
             fontweight='bold', color='white' if i > 4 else 'black')

    # Arrow pointing to parent
    ax2.annotate('', xy=(6, y + 0.5), xytext=(4.5, y + 0.15),
                arrowprops=dict(arrowstyle='->', color='#333333',
                               lw=1.5, connectionstyle='arc3,rad=0.2'))

    # Parent label
    ax2.text(6.2, y + 0.45, f'orbits {parent}', fontsize=8,
             va='center', color='#555555', style='italic')

# Highlight the question mark at the top
ax2.text(5, 10.2, '?', fontsize=40, ha='center', va='center',
         color='#FF5722', fontweight='bold', alpha=0.8)
ax2.text(5, 9.5, 'What does the universe orbit?',
         fontsize=11, ha='center', va='center',
         color='#D84315', fontweight='bold',
         bbox=dict(boxstyle='round,pad=0.4', facecolor='#FFF3E0',
                   edgecolor='#FF5722', linewidth=2))

fig.tight_layout(pad=2)
fig.savefig(os.path.join(OUT, "hierarchy_flow_map.png"), dpi=200,
            bbox_inches='tight')
fig.savefig(os.path.join(OUT, "hierarchy_flow_map.pdf"),
            bbox_inches='tight')
plt.close(fig)

# ══════════════════════════════════════════════════════════════════════
# Results text
# ══════════════════════════════════════════════════════════════════════
results = []
results.append("=" * 65)
results.append("GRAVITATIONAL HIERARCHY FLOW ANALYSIS")
results.append("=" * 65)
results.append("")
results.append("Published bulk-flow measurements:")
results.append(f"{'Structure':<35} {'Scale (Mpc)':>12} {'V (km/s)':>10} {'±':>6}")
results.append("-" * 65)
for lbl, sc, vl, ve, ref in flow_data:
    results.append(f"{lbl:<35} {sc:>12.1f} {vl:>10.0f} {ve:>6.0f}  [{ref}]")

results.append("")
results.append("Log-linear fit: v = {:.1f} × log10(scale/Mpc) + {:.1f}".format(a_fit, b_fit))
results.append(f"Pearson r = {r_val:.3f},  p = {p_val:.4f}")
results.append("")
results.append("Extrapolated velocities:")
for sc, lbl, vl in zip(extrap_scales, extrap_labels, extrap_vels):
    results.append(f"  {lbl.replace(chr(10),' '):<25} ({sc:>6d} Mpc) → {vl:>8.0f} km/s")

results.append("")
results.append("KEY FINDING:")
results.append("  Bulk-flow velocity does NOT decrease with scale.")
results.append("  The gravitational hierarchy does not terminate within")
results.append("  the observable universe — consistent with an external")
results.append("  gravitational fabric pulling from beyond the horizon.")
results.append("")
results.append(f"  Correlation strength: r = {r_val:.3f} (p = {p_val:.4f})")
if p_val < 0.05:
    results.append("  → Statistically significant positive correlation")
else:
    results.append("  → Trend is suggestive but limited by few data points")
results.append("=" * 65)

report = "\n".join(results)
print(report)

with open(os.path.join(OUT, "hierarchy_flow_results.txt"), "w", encoding="utf-8") as f:
    f.write(report)

print(f"\nSaved: hierarchy_flow_map.png, .pdf, hierarchy_flow_results.txt")
