"""
Dark Energy Equation of State Evolution Diagram
Comparing ΛCDM (w = -1 constant) vs Dimensional Pressure-Release prediction w(t) ≠ -1.

Shows how our model predicts a time-varying w that is testable by DESI/Euclid.
Output: diagrams/output/w_evolution.png
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import os

os.makedirs("output", exist_ok=True)

fig, (ax_main, ax_zoom) = plt.subplots(1, 2, figsize=(18, 7),
                                         gridspec_kw={'width_ratios': [2, 1]})
fig.patch.set_facecolor('#0a0a1a')

# ===== Main panel: w(z) over full redshift range =====
ax = ax_main
ax.set_facecolor('#0a0a1a')

z = np.linspace(0, 3, 500)  # Redshift

# Model 1: ΛCDM — w = -1 exactly
w_lcdm = np.full_like(z, -1.0)

# Model 2: CPL parameterization (current best-fit with DESI hints)
# w(z) = w0 + wa * z/(1+z)
w0_cpl = -0.82  # DESI 2024 hint
wa_cpl = -0.75  # DESI 2024 hint
w_cpl = w0_cpl + wa_cpl * z / (1 + z)

# Model 3: Our dimensional pressure-release prediction
# Early universe: pressure dominated, w > -1 (less negative)
# Transition around z ~ 0.7: w crosses -1
# Present: w < -1 (phantom) as external suction dominates
# Functional form: w(z) = -1 + A * exp(-z/z_c) * (z - z_cross)/z_cross
z_cross = 0.7   # Transition redshift
A = 0.35         # Amplitude of deviation
z_c = 1.5        # Characteristic scale
w_pressure = -1.0 + A * np.exp(-z / z_c) * (z - z_cross) / z_cross
# Ensure physically reasonable behavior at high z
w_pressure = np.clip(w_pressure, -2.0, 0.0)

# Model 4: External suction only (slightly different curve)
w_suction = -1.0 - 0.15 * np.exp(-z / 0.5)

# Plot models
ax.fill_between(z, -1.3, -0.7, color='#444444', alpha=0.15, label='_nolegend_')
ax.axhline(y=-1, color='#888888', linewidth=1, linestyle=':', alpha=0.5)
ax.axhline(y=-1/3, color='#444444', linewidth=1, linestyle=':', alpha=0.3)

ax.plot(z, w_lcdm, color='#ff4444', linewidth=3, linestyle='--', label='ΛCDM: w = −1 (constant)')
ax.plot(z, w_cpl, color='#ffaa00', linewidth=2.5, linestyle='-.', label='CPL (DESI 2024 hint)')
ax.plot(z, w_pressure, color='#44ff44', linewidth=3, label='Dimensional Pressure-Release (This Work)')
ax.plot(z, w_suction, color='#4488ff', linewidth=2.5, linestyle=':', label='External Suction Only')

# Phantom divide
ax.text(3.05, -1.0, 'w = −1', color='#888888', fontsize=8, va='center')
ax.text(3.05, -1/3, 'w = −⅓', color='#666666', fontsize=7, va='center')

# Annotations
ax.annotate('PHANTOM\nREGIME\n(w < −1)', xy=(0.3, -1.25), color='#8844ff', fontsize=8,
             ha='center', fontweight='bold', alpha=0.7)
ax.annotate('QUINTESSENCE\nREGIME\n(−1 < w < −⅓)', xy=(2.5, -0.65), color='#ff8844', fontsize=8,
             ha='center', fontweight='bold', alpha=0.7)

# Transition point
ax.plot(z_cross, -1.0, 'o', color='#44ff44', markersize=12, zorder=10, alpha=0.8)
ax.annotate('TRANSITION\nz ≈ 0.7', xy=(z_cross, -1.0), xytext=(z_cross + 0.5, -0.7),
             arrowprops=dict(arrowstyle='->', color='#44ff44', lw=2),
             color='#44ff44', fontsize=9, fontweight='bold')

# "We are here" marker
ax.plot(0, w_pressure[0], 'D', color='#ffff00', markersize=10, zorder=10)
ax.annotate('NOW\n(z = 0)', xy=(0, w_pressure[0]), xytext=(0.3, -1.35),
             arrowprops=dict(arrowstyle='->', color='#ffff00', lw=2),
             color='#ffff00', fontsize=9, fontweight='bold')

ax.set_xlabel('Redshift z (lookback time →)', color='white', fontsize=12, fontweight='bold')
ax.set_ylabel('Equation of State w', color='white', fontsize=12, fontweight='bold')
ax.set_title('Dark Energy Equation of State: Model Comparison',
              color='white', fontsize=14, fontweight='bold', pad=15)
ax.legend(loc='upper right', fontsize=9, facecolor='#1a1a2a', edgecolor='#444444',
           labelcolor='white')
ax.set_ylim(-1.5, -0.3)
ax.set_xlim(-0.1, 3.2)
ax.tick_params(colors='#888888', labelsize=9)
ax.spines['bottom'].set_color('#444444')
ax.spines['left'].set_color('#444444')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.grid(True, alpha=0.1, color='#444444')

# ===== Zoom panel: What experiments will see =====
ax = ax_zoom
ax.set_facecolor('#0a0a1a')

z_zoom = np.linspace(0, 1.5, 300)
w_lcdm_z = np.full_like(z_zoom, -1.0)
w_pressure_z = -1.0 + A * np.exp(-z_zoom / z_c) * (z_zoom - z_cross) / z_cross
w_cpl_z = w0_cpl + wa_cpl * z_zoom / (1 + z_zoom)

# Simulated "data points" with error bars (representative of DESI/Euclid sensitivity)
np.random.seed(42)
z_data = np.array([0.1, 0.3, 0.5, 0.7, 0.9, 1.1, 1.3])
w_data_true = -1.0 + A * np.exp(-z_data / z_c) * (z_data - z_cross) / z_cross
w_errors = np.array([0.08, 0.06, 0.05, 0.04, 0.05, 0.07, 0.10])
w_data = w_data_true + np.random.normal(0, w_errors * 0.5)

ax.fill_between(z_zoom, -1.15, -0.85, color='#ff4444', alpha=0.08, label='_nolegend_')
ax.axhline(y=-1, color='#ff4444', linewidth=2, linestyle='--', alpha=0.5, label='ΛCDM')
ax.plot(z_zoom, w_pressure_z, color='#44ff44', linewidth=3, label='Our Prediction')
ax.errorbar(z_data, w_data, yerr=w_errors, fmt='o', color='#ffcc00',
             markersize=6, capsize=4, linewidth=1.5, label='Simulated DESI/Euclid data')

# Highlight the detectable deviation
z_fill = z_zoom[z_zoom < 0.7]
w_fill = -1.0 + A * np.exp(-z_fill / z_c) * (z_fill - z_cross) / z_cross
ax.fill_between(z_fill, -1.0, w_fill, color='#44ff44', alpha=0.15)

z_fill2 = z_zoom[z_zoom > 0.7]
w_fill2 = -1.0 + A * np.exp(-z_fill2 / z_c) * (z_fill2 - z_cross) / z_cross
ax.fill_between(z_fill2, -1.0, w_fill2, color='#4488ff', alpha=0.15)

ax.text(0.35, -1.12, 'Phantom\n(external\nsuction)', color='#8844ff', fontsize=7,
         ha='center', fontweight='bold', alpha=0.8)
ax.text(1.1, -0.88, 'Quintessence\n(dimensional\npressure)', color='#ff8844', fontsize=7,
         ha='center', fontweight='bold', alpha=0.8)

ax.set_xlabel('Redshift z', color='white', fontsize=11, fontweight='bold')
ax.set_ylabel('w(z)', color='white', fontsize=11, fontweight='bold')
ax.set_title('Detectable by DESI + Euclid\n(2024–2030)',
              color='#ffcc00', fontsize=11, fontweight='bold', pad=10)
ax.legend(loc='upper right', fontsize=8, facecolor='#1a1a2a', edgecolor='#444444',
           labelcolor='white')
ax.set_ylim(-1.25, -0.75)
ax.set_xlim(-0.05, 1.55)
ax.tick_params(colors='#888888', labelsize=8)
ax.spines['bottom'].set_color('#444444')
ax.spines['left'].set_color('#444444')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.grid(True, alpha=0.1, color='#444444')

# Main title
fig.suptitle('Testable Prediction: Dark Energy Equation of State w(z)',
             color='white', fontsize=16, fontweight='bold', y=0.99)

fig.text(0.5, 0.01,
         'Our model predicts w crosses −1 at z ≈ 0.7 — detectable by DESI/Euclid within 3–5 years  |  '
         'DESI 2024 already hints at w₀ ≈ −0.82, wₐ ≈ −0.75',
         color='#888888', fontsize=9, ha='center', style='italic',
         transform=fig.transFigure)

plt.tight_layout(rect=[0, 0.04, 1, 0.94])
plt.savefig('output/w_evolution.png', dpi=200, bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
plt.savefig('output/w_evolution.pdf', bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
print("Saved: output/w_evolution.png & .pdf")
plt.close()
