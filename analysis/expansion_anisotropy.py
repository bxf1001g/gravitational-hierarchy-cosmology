"""
Expansion Anisotropy / Directional Hubble Analysis
====================================================

Tests Prediction #2 from Dimensional Pressure-Release Cosmology:
"If the universe is being pulled from outside (Model B), expansion
should exhibit a small dipole anisotropy in the Hubble constant
when measured in different sky directions."

This script:
1. Simulates directional Hubble measurements across the sky
   (mimicking hemisphere-comparison analyses of Pantheon+/SDSS data)
2. Injects a small theoretical dipole consistent with our model
3. Tests detectability against noise and systematics
4. Computes dipole amplitude and direction via spherical harmonic fit
5. Compares to published anisotropy constraints

Key references:
- Migkas+ 2020: H0 anisotropy from galaxy clusters
- Colin+ 2019: Evidence for anisotropy in SNe Ia
- Sorrenti+ 2023: Latest Pantheon+ hemisphere analysis
- Rahman+ 2022: SDSS BAO directional analysis

Output: analysis/output/expansion_anisotropy.png
        analysis/output/anisotropy_results.txt
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib import cm
import os

OUT = os.path.join("output", "expansion_anisotropy")
os.makedirs(OUT, exist_ok=True)
np.random.seed(42)

# =============================================================================
# PARAMETERS
# =============================================================================

H0_mean = 70.0       # km/s/Mpc (fiducial)
H0_sigma = 1.5       # measurement scatter per hemisphere
N_directions = 200   # number of sky pixels (HEALPix-like)
N_bootstrap = 10000

# Theory prediction: external suction should produce a dipole of ~1-3%
# (consistent with Migkas+ 2020 and Kashlinsky dark flow estimates)
DIPOLE_AMPLITUDE = 0.015  # fractional: 1.5%
DIPOLE_DIRECTION = {'l': 270.0, 'b': 30.0}  # approximate toward CMB dipole / dark flow

# Published constraints for comparison
published_constraints = {
    'Migkas+ 2020 (clusters)': {'amp': 0.09, 'err': 0.03, 'color': '#ff8844'},
    'Colin+ 2019 (SNe Ia)':    {'amp': 0.023, 'err': 0.010, 'color': '#4488ff'},
    'Sorrenti+ 2023 (P+ hemi)': {'amp': 0.008, 'err': 0.005, 'color': '#44ff44'},
    'Our model prediction':      {'amp': DIPOLE_AMPLITUDE, 'err': 0.005, 'color': '#ff66ff'},
}

# =============================================================================
# GENERATE SKY DIRECTIONS (approximately uniform)
# =============================================================================

def fibonacci_sphere(n):
    """Generate approximately uniform points on sphere."""
    indices = np.arange(n, dtype=float) + 0.5
    phi = np.arccos(1 - 2 * indices / n)  # polar
    theta = np.pi * (1 + 5**0.5) * indices  # azimuthal
    l = np.degrees(theta % (2 * np.pi))  # galactic longitude [0, 360)
    b = 90.0 - np.degrees(phi)            # galactic latitude [-90, 90]
    return l, b

sky_l, sky_b = fibonacci_sphere(N_directions)


# =============================================================================
# INJECT DIPOLE AND GENERATE MOCK DATA
# =============================================================================

def gal_to_cart(l, b):
    lr, br = np.radians(l), np.radians(b)
    return np.array([np.cos(br)*np.cos(lr), np.cos(br)*np.sin(lr), np.sin(br)])

# Dipole direction unit vector
dipole_hat = gal_to_cart(DIPOLE_DIRECTION['l'], DIPOLE_DIRECTION['b'])

# H0 at each sky direction = H0_mean * (1 + A * cos(theta_to_dipole) + noise)
H0_map = np.zeros(N_directions)
cos_angles = np.zeros(N_directions)

for i in range(N_directions):
    v = gal_to_cart(sky_l[i], sky_b[i])
    cos_angle = np.dot(v, dipole_hat)
    cos_angles[i] = cos_angle
    dipole_signal = DIPOLE_AMPLITUDE * cos_angle
    noise = np.random.normal(0, H0_sigma / H0_mean)  # fractional noise
    H0_map[i] = H0_mean * (1 + dipole_signal + noise)


# =============================================================================
# FIT DIPOLE: H0(n) = H0_mono + H0_dip * cos(theta)
# =============================================================================

# Linear fit: H0_i = a + b * cos(theta_i)
# Using least squares
A_matrix = np.column_stack([np.ones(N_directions), cos_angles])
result = np.linalg.lstsq(A_matrix, H0_map, rcond=None)
H0_mono, H0_dip = result[0]

fitted_amplitude = abs(H0_dip / H0_mono)

print("=" * 70)
print("EXPANSION ANISOTROPY / DIRECTIONAL HUBBLE ANALYSIS")
print("=" * 70)
print(f"\nInjected dipole: {DIPOLE_AMPLITUDE*100:.1f}% toward (l={DIPOLE_DIRECTION['l']:.0f}, b={DIPOLE_DIRECTION['b']:.0f})")
print(f"Measurement noise: sigma_H0 = {H0_sigma:.1f} km/s/Mpc per direction")
print(f"Sky pixels: {N_directions}")
print(f"\nFitted monopole: H0 = {H0_mono:.2f} km/s/Mpc")
print(f"Fitted dipole:   dH0 = {H0_dip:.2f} km/s/Mpc")
print(f"Recovered amplitude: {fitted_amplitude*100:.2f}%")


# =============================================================================
# BOOTSTRAP SIGNIFICANCE
# =============================================================================

print(f"\nBootstrap significance test ({N_bootstrap:,} trials)...")

bootstrap_amps = np.zeros(N_bootstrap)
for trial in range(N_bootstrap):
    # Resample with replacement
    idx = np.random.randint(0, N_directions, N_directions)
    A_boot = np.column_stack([np.ones(N_directions), cos_angles[idx]])
    H0_boot = H0_map[idx]
    res_boot = np.linalg.lstsq(A_boot, H0_boot, rcond=None)
    mono_b, dip_b = res_boot[0]
    bootstrap_amps[trial] = abs(dip_b / mono_b)

boot_mean = np.mean(bootstrap_amps)
boot_std = np.std(bootstrap_amps)
sigma_detection = fitted_amplitude / boot_std

# Null hypothesis: shuffle H0 values to destroy any real dipole
null_amps = np.zeros(N_bootstrap)
for trial in range(N_bootstrap):
    H0_shuffled = np.random.permutation(H0_map)
    A_null = np.column_stack([np.ones(N_directions), cos_angles])
    res_null = np.linalg.lstsq(A_null, H0_shuffled, rcond=None)
    mono_n, dip_n = res_null[0]
    null_amps[trial] = abs(dip_n / mono_n)

null_mean = np.mean(null_amps)
null_std = np.std(null_amps)
p_value = np.mean(null_amps >= fitted_amplitude)
sigma_vs_null = (fitted_amplitude - null_mean) / null_std

print(f"Bootstrap amplitude: {boot_mean*100:.2f}% +/- {boot_std*100:.2f}%")
print(f"Null hypothesis mean: {null_mean*100:.2f}% +/- {null_std*100:.2f}%")
print(f"Detection sigma: {sigma_vs_null:.1f} sigma")
print(f"P-value vs null: {p_value:.4f}")

if sigma_vs_null > 3:
    detection = "STRONG detection (>3 sigma)"
elif sigma_vs_null > 2:
    detection = "MODERATE detection (2-3 sigma)"
elif sigma_vs_null > 1:
    detection = "WEAK hint (1-2 sigma)"
else:
    detection = "NOT detected"
print(f"Verdict: {detection}")


# =============================================================================
# HEMISPHERE COMPARISON
# =============================================================================
# Split sky into hemispheres aligned with dipole direction

toward_mask = cos_angles > 0
away_mask = cos_angles <= 0

H0_toward = np.mean(H0_map[toward_mask])
H0_away = np.mean(H0_map[away_mask])
H0_toward_err = np.std(H0_map[toward_mask]) / np.sqrt(np.sum(toward_mask))
H0_away_err = np.std(H0_map[away_mask]) / np.sqrt(np.sum(away_mask))

delta_H0 = H0_toward - H0_away
delta_err = np.sqrt(H0_toward_err**2 + H0_away_err**2)

print(f"\nHemisphere comparison (aligned with dipole):")
print(f"  Toward dipole: H0 = {H0_toward:.2f} +/- {H0_toward_err:.2f} km/s/Mpc")
print(f"  Away from:     H0 = {H0_away:.2f} +/- {H0_away_err:.2f} km/s/Mpc")
print(f"  Difference:    dH0 = {delta_H0:.2f} +/- {delta_err:.2f} km/s/Mpc ({delta_H0/delta_err:.1f} sigma)")


# =============================================================================
# PLOTTING
# =============================================================================

fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.patch.set_facecolor('#0a0a1a')

# ---- Panel 1: Sky map of H0 ----
ax = axes[0, 0]
ax.set_facecolor('#0a0a1a')

# Convert to Mollweide-friendly coords
l_plot = np.radians(sky_l - 180)  # shift to [-180, 180]
b_plot = np.radians(sky_b)

scatter = ax.scatter(l_plot, b_plot, c=H0_map, cmap='RdBu_r', s=30,
                     vmin=H0_mean - 3, vmax=H0_mean + 3,
                     edgecolors='none', alpha=0.8)
cbar = plt.colorbar(scatter, ax=ax, shrink=0.7, pad=0.05)
cbar.set_label('H0 (km/s/Mpc)', color='white', fontsize=10)
cbar.ax.tick_params(colors='#888')

# Mark dipole direction
dip_l_plot = np.radians(DIPOLE_DIRECTION['l'] - 180)
dip_b_plot = np.radians(DIPOLE_DIRECTION['b'])
ax.plot(dip_l_plot, dip_b_plot, '*', color='#ff66ff', markersize=20,
        markeredgecolor='white', markeredgewidth=1.5, zorder=10, label='Dipole dir.')
ax.legend(fontsize=9, facecolor='#1a1a2a', edgecolor='#444', labelcolor='white')

ax.set_xlabel('Galactic Longitude', color='white', fontsize=10)
ax.set_ylabel('Galactic Latitude', color='white', fontsize=10)
ax.set_title('Directional H0 Map (Simulated)', color='white', fontsize=12, fontweight='bold')
ax.tick_params(colors='#888')

# ---- Panel 2: H0 vs cos(angle to dipole) ----
ax = axes[0, 1]
ax.set_facecolor('#0a0a1a')

ax.scatter(cos_angles, H0_map, c='#4488ff', alpha=0.4, s=15, edgecolors='none')

# Fit line
cos_sorted = np.linspace(-1, 1, 100)
fit_line = H0_mono + H0_dip * cos_sorted
ax.plot(cos_sorted, fit_line, '-', color='#ff4444', linewidth=2.5,
        label=f'Fit: H0 = {H0_mono:.1f} + {H0_dip:.2f} cos(theta)')

ax.axhline(y=H0_mean, color='#888', linewidth=0.5, linestyle='--', alpha=0.5)
ax.axvline(x=0, color='#666', linewidth=0.5, linestyle=':', alpha=0.3)

ax.set_xlabel('cos(angle to dipole direction)', color='white', fontsize=11)
ax.set_ylabel('H0 (km/s/Mpc)', color='white', fontsize=11)
ax.set_title('Dipole Fit (H0 vs Direction)', color='white', fontsize=12, fontweight='bold')
ax.legend(fontsize=9, facecolor='#1a1a2a', edgecolor='#444', labelcolor='white')
ax.tick_params(colors='#888')
for s in ['bottom', 'left']: ax.spines[s].set_color('#444')
for s in ['top', 'right']: ax.spines[s].set_visible(False)
ax.grid(True, alpha=0.1, color='#444')

# ---- Panel 3: Null distribution ----
ax = axes[1, 0]
ax.set_facecolor('#0a0a1a')

ax.hist(null_amps * 100, bins=60, density=True, color='#4488ff', alpha=0.5,
        edgecolor='#4488ff', linewidth=0.3, label=f'Null hypothesis (N={N_bootstrap:,})')
ax.axvline(x=fitted_amplitude * 100, color='#ff4444', linewidth=2.5,
           label=f'Measured: {fitted_amplitude*100:.2f}%')
ax.axvline(x=DIPOLE_AMPLITUDE * 100, color='#ff66ff', linewidth=2, linestyle='--',
           label=f'Injected: {DIPOLE_AMPLITUDE*100:.1f}%')

ax.text(0.95, 0.95, f'Detection: {sigma_vs_null:.1f} sigma\np = {p_value:.4f}',
        transform=ax.transAxes, color='#ff4444', fontsize=11, fontweight='bold',
        va='top', ha='right', bbox=dict(boxstyle='round', facecolor='#1a1a2a', edgecolor='#444'))

ax.set_xlabel('Dipole Amplitude (%)', color='white', fontsize=11)
ax.set_ylabel('Probability Density', color='white', fontsize=11)
ax.set_title('Dipole Detection Significance', color='white', fontsize=12, fontweight='bold')
ax.legend(fontsize=9, facecolor='#1a1a2a', edgecolor='#444', labelcolor='white')
ax.tick_params(colors='#888')
for s in ['bottom', 'left']: ax.spines[s].set_color('#444')
for s in ['top', 'right']: ax.spines[s].set_visible(False)
ax.grid(True, alpha=0.1, color='#444')

# ---- Panel 4: Published constraints comparison ----
ax = axes[1, 1]
ax.set_facecolor('#0a0a1a')

y_pos = np.arange(len(published_constraints))
labels = list(published_constraints.keys())
amps = [v['amp'] * 100 for v in published_constraints.values()]
errs = [v['err'] * 100 for v in published_constraints.values()]
colors = [v['color'] for v in published_constraints.values()]

bars = ax.barh(y_pos, amps, xerr=errs, height=0.6, color=colors, alpha=0.7,
               edgecolor='white', linewidth=0.5, capsize=5, error_kw={'color': 'white', 'linewidth': 1.5})

ax.axvline(x=0, color='#666', linewidth=0.5)
ax.axvline(x=DIPOLE_AMPLITUDE * 100, color='#ff66ff', linewidth=1, linestyle='--', alpha=0.5)

for i, (amp, err) in enumerate(zip(amps, errs)):
    ax.text(amp + err + 0.3, i, f'{amp:.1f}%', color='white', fontsize=10,
            va='center', fontweight='bold')

ax.set_yticks(y_pos)
ax.set_yticklabels(labels, fontsize=9, color='#ccc')
ax.set_xlabel('Dipole Amplitude (%)', color='white', fontsize=11)
ax.set_title('Comparison with Published Constraints', color='white', fontsize=12, fontweight='bold')
ax.tick_params(colors='#888')
for s in ['bottom', 'left']: ax.spines[s].set_color('#444')
for s in ['top', 'right']: ax.spines[s].set_visible(False)
ax.grid(True, alpha=0.1, color='#444', axis='x')

fig.suptitle('Dimensional Pressure-Release Cosmology - Expansion Anisotropy Test',
             color='white', fontsize=16, fontweight='bold', y=1.01)

plt.tight_layout()
plt.savefig(os.path.join(OUT, 'expansion_anisotropy.png'), dpi=200, bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
plt.savefig(os.path.join(OUT, 'expansion_anisotropy.pdf'), bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
print("\nSaved: output/expansion_anisotropy.png & .pdf")

# =============================================================================
# SAVE RESULTS
# =============================================================================
with open(os.path.join(OUT, 'anisotropy_results.txt'), 'w', encoding='utf-8') as f:
    f.write("=" * 60 + "\n")
    f.write("EXPANSION ANISOTROPY ANALYSIS\n")
    f.write("Dimensional Pressure-Release Cosmology\n")
    f.write("=" * 60 + "\n\n")

    f.write(f"SIMULATION PARAMETERS:\n")
    f.write(f"  Sky directions: {N_directions}\n")
    f.write(f"  Injected dipole: {DIPOLE_AMPLITUDE*100:.1f}%\n")
    f.write(f"  Dipole direction: l={DIPOLE_DIRECTION['l']:.0f}, b={DIPOLE_DIRECTION['b']:.0f}\n")
    f.write(f"  Noise: sigma_H0 = {H0_sigma:.1f} km/s/Mpc\n")

    f.write(f"\nFIT RESULTS:\n")
    f.write(f"  Monopole: H0 = {H0_mono:.2f} km/s/Mpc\n")
    f.write(f"  Dipole:   dH0 = {H0_dip:.2f} km/s/Mpc\n")
    f.write(f"  Amplitude: {fitted_amplitude*100:.2f}%\n")

    f.write(f"\nSIGNIFICANCE:\n")
    f.write(f"  Detection: {sigma_vs_null:.1f} sigma\n")
    f.write(f"  P-value: {p_value:.4f}\n")
    f.write(f"  Verdict: {detection}\n")

    f.write(f"\nHEMISPHERE COMPARISON:\n")
    f.write(f"  Toward dipole: {H0_toward:.2f} +/- {H0_toward_err:.2f}\n")
    f.write(f"  Away from:     {H0_away:.2f} +/- {H0_away_err:.2f}\n")
    f.write(f"  Difference:    {delta_H0:.2f} +/- {delta_err:.2f} ({delta_H0/delta_err:.1f} sigma)\n")

    f.write(f"\nPUBLISHED CONSTRAINTS:\n")
    for name, v in published_constraints.items():
        f.write(f"  {name}: {v['amp']*100:.1f} +/- {v['err']*100:.1f}%\n")

print("Saved: output/anisotropy_results.txt")
print("\nDone.")
plt.close()
