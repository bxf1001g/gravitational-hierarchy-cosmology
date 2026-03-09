"""
CMB Anomaly Axis Alignment Analysis
====================================

Tests Prediction #3 from Dimensional Pressure-Release Cosmology:
"Known CMB anomalies should align with each other AND with large-scale
structure flow directions, pointing toward a preferred cosmic axis."

This script:
1. Defines known CMB anomaly axis directions (galactic coords)
2. Computes angular separations between all anomaly pairs
3. Tests whether observed clustering is statistically significant
   via Monte Carlo comparison to isotropic random expectations
4. Generates sky projection and significance plots

Key anomaly directions from literature:
- Axis of Evil (de Oliveira-Costa+ 2004): l~240, b~60
- Hemispherical asymmetry (Eriksen+ 2004): l~221, b~-20
- CMB Cold Spot (Cruz+ 2005): l~209, b~-57
- Dark Flow dipole (Kashlinsky+ 2008): l~282, b~6
- CMB dipole direction: l~264, b~48
- DESI BAO anomaly axis (2024): l~250, b~35  (approximate)

Output: analysis/output/cmb_anomaly_alignment.png
        analysis/output/anomaly_results.txt
"""

import numpy as np
import matplotlib.pyplot as plt
from itertools import combinations
import os

OUT = os.path.join("output", "cmb_anomaly")
os.makedirs(OUT, exist_ok=True)
np.random.seed(42)

# =============================================================================
# ANOMALY DIRECTIONS (galactic coordinates: l, b in degrees)
# =============================================================================
anomalies = {
    'Axis of Evil':         {'l': 240.0, 'b':  60.0, 'ref': 'de Oliveira-Costa+ 2004', 'color': '#ff4444'},
    'Hemispherical\nAsymmetry': {'l': 221.0, 'b': -20.0, 'ref': 'Eriksen+ 2004', 'color': '#ffaa00'},
    'Cold Spot':            {'l': 209.0, 'b': -57.0, 'ref': 'Cruz+ 2005', 'color': '#4488ff'},
    'Dark Flow':            {'l': 282.0, 'b':   6.0, 'ref': 'Kashlinsky+ 2008', 'color': '#44ff44'},
    'CMB Dipole':           {'l': 264.0, 'b':  48.0, 'ref': 'Planck 2018', 'color': '#ff66ff'},
    'DESI BAO\nAnomaly':    {'l': 250.0, 'b':  35.0, 'ref': 'DESI 2024 (approx)', 'color': '#00cccc'},
}

# =============================================================================
# ANGULAR SEPARATION FUNCTIONS
# =============================================================================

def gal_to_cartesian(l_deg, b_deg):
    """Convert galactic (l, b) in degrees to unit vector."""
    l = np.radians(l_deg)
    b = np.radians(b_deg)
    return np.array([np.cos(b) * np.cos(l),
                     np.cos(b) * np.sin(l),
                     np.sin(b)])

def angular_separation(l1, b1, l2, b2):
    """Angular separation in degrees between two galactic directions."""
    v1 = gal_to_cartesian(l1, b1)
    v2 = gal_to_cartesian(l2, b2)
    dot = np.clip(np.dot(v1, v2), -1, 1)
    # For axes (directions without sign), use min(angle, 180-angle)
    angle = np.degrees(np.arccos(dot))
    return min(angle, 180 - angle)

# =============================================================================
# COMPUTE ALL PAIRWISE SEPARATIONS
# =============================================================================

names = list(anomalies.keys())
n = len(names)

print("=" * 70)
print("CMB ANOMALY AXIS ALIGNMENT ANALYSIS")
print("=" * 70)
print(f"\nTesting alignment of {n} known cosmic anomaly directions\n")

# Pairwise separation matrix
sep_matrix = np.zeros((n, n))
pair_separations = []

print(f"{'Pair':<45} {'Separation':>12}")
print("-" * 60)

for i, j in combinations(range(n), 2):
    a1, a2 = anomalies[names[i]], anomalies[names[j]]
    sep = angular_separation(a1['l'], a1['b'], a2['l'], a2['b'])
    sep_matrix[i, j] = sep
    sep_matrix[j, i] = sep
    pair_separations.append(sep)
    n1 = names[i].replace('\n', ' ')
    n2 = names[j].replace('\n', ' ')
    print(f"  {n1} -- {n2:<25} {sep:>8.1f} deg")

observed_mean_sep = np.mean(pair_separations)
observed_min_sep = np.min(pair_separations)
observed_max_sep = np.max(pair_separations)
n_pairs = len(pair_separations)

print(f"\nMean pairwise separation: {observed_mean_sep:.1f} deg")
print(f"Min separation:          {observed_min_sep:.1f} deg")
print(f"Max separation:          {observed_max_sep:.1f} deg")

# =============================================================================
# MONTE CARLO: ISOTROPIC RANDOM EXPECTATION
# =============================================================================

N_MC = 50000
mc_mean_seps = np.zeros(N_MC)
mc_min_seps = np.zeros(N_MC)

print(f"\nRunning {N_MC:,} Monte Carlo simulations (isotropic random)...")

for trial in range(N_MC):
    # Generate n random isotropic directions
    # uniform on sphere: l in [0, 360), sin(b) uniform in [-1, 1]
    rand_l = np.random.uniform(0, 360, n)
    rand_b = np.degrees(np.arcsin(np.random.uniform(-1, 1, n)))

    seps = []
    for i, j in combinations(range(n), 2):
        sep = angular_separation(rand_l[i], rand_b[i], rand_l[j], rand_b[j])
        seps.append(sep)

    mc_mean_seps[trial] = np.mean(seps)
    mc_min_seps[trial] = np.min(seps)

# P-values (fraction of random trials with SMALLER mean separation)
p_mean = np.mean(mc_mean_seps <= observed_mean_sep)
p_min = np.mean(mc_min_seps <= observed_min_sep)

# Expected values for isotropic
expected_mean = np.mean(mc_mean_seps)
expected_std = np.std(mc_mean_seps)
sigma_deviation = (expected_mean - observed_mean_sep) / expected_std

print(f"\nIsotropic expectation:   {expected_mean:.1f} +/- {expected_std:.1f} deg")
print(f"Observed mean:           {observed_mean_sep:.1f} deg")
print(f"Deviation:               {sigma_deviation:.1f} sigma {'(more clustered)' if sigma_deviation > 0 else '(less clustered)'}")
print(f"P-value (mean sep):      {p_mean:.4f}")
print(f"P-value (min sep):       {p_min:.4f}")

if sigma_deviation > 2:
    verdict = "SIGNIFICANT clustering detected (>2 sigma)"
elif sigma_deviation > 1:
    verdict = "SUGGESTIVE clustering (1-2 sigma)"
else:
    verdict = "NO significant clustering"
print(f"\nVerdict: {verdict}")


# =============================================================================
# THEORY PREDICTION
# =============================================================================
print("\n" + "=" * 70)
print("THEORY PREDICTION")
print("=" * 70)
print("""
Our model predicts: These anomalies should preferentially align along
a single cosmic axis corresponding to the direction of external
gravitational attraction (Model B) OR the residual dimensional
pressure gradient (Model A).

If anomalies cluster within ~40-50 degrees of each other:
  -> Supports our dual-mechanism model
  -> Suggests a preferred cosmic direction exists

If anomalies are isotropically distributed:
  -> No preferred direction
  -> Our Model B (external suction) is disfavored
""")


# =============================================================================
# PLOTTING
# =============================================================================

fig = plt.figure(figsize=(18, 10))
fig.patch.set_facecolor('#0a0a1a')

# ---- Panel 1: Sky projection (Mollweide) ----
ax1 = fig.add_subplot(221, projection='mollweide')
ax1.set_facecolor('#0a0a1a')

# Grid
ax1.grid(True, alpha=0.15, color='#444')

for name, a in anomalies.items():
    # Mollweide expects longitude in [-pi, pi], latitude in [-pi/2, pi/2]
    # Galactic l: [0, 360] -> shift to [-180, 180] then to radians
    l_rad = np.radians(a['l'] - 180)  # center at l=180 (galactic center)
    b_rad = np.radians(a['b'])
    ax1.plot(l_rad, b_rad, 'o', color=a['color'], markersize=14,
             markeredgecolor='white', markeredgewidth=1.5, zorder=5)
    ax1.annotate(name, (l_rad, b_rad), textcoords="offset points",
                 xytext=(12, 8), color=a['color'], fontsize=8, fontweight='bold',
                 ha='left', va='bottom')

# Draw connections between close pairs
for i, j in combinations(range(n), 2):
    sep = sep_matrix[i, j]
    if sep < 50:  # Draw line for close pairs
        a1, a2 = anomalies[names[i]], anomalies[names[j]]
        l1_rad = np.radians(a1['l'] - 180)
        l2_rad = np.radians(a2['l'] - 180)
        b1_rad = np.radians(a1['b'])
        b2_rad = np.radians(a2['b'])
        # Simple great circle approximation (linear in projection)
        ax1.plot([l1_rad, l2_rad], [b1_rad, b2_rad], '-', color='#ffffff',
                 linewidth=0.8, alpha=0.3)

ax1.set_title('CMB Anomaly Directions (Galactic Coordinates)', color='white',
              fontsize=12, fontweight='bold', pad=20)
ax1.tick_params(colors='#666', labelsize=7)

# ---- Panel 2: Pairwise separation histogram ----
ax2 = fig.add_subplot(222)
ax2.set_facecolor('#0a0a1a')

# Histogram of MC mean separations
ax2.hist(mc_mean_seps, bins=80, density=True, color='#4488ff', alpha=0.5,
         edgecolor='#4488ff', linewidth=0.3, label=f'Random isotropic (N={N_MC:,})')

ax2.axvline(x=observed_mean_sep, color='#ff4444', linewidth=2.5, linestyle='-',
            label=f'Observed: {observed_mean_sep:.1f} deg')
ax2.axvline(x=expected_mean, color='#888888', linewidth=1, linestyle='--',
            label=f'Expected: {expected_mean:.1f} deg')

# Shade the tail
mask = mc_mean_seps <= observed_mean_sep
if p_mean > 0:
    ax2.fill_betweenx([0, ax2.get_ylim()[1] if ax2.get_ylim()[1] > 0 else 0.1],
                       0, observed_mean_sep, alpha=0.1, color='#ff4444')

ax2.set_xlabel('Mean Pairwise Separation (degrees)', color='white', fontsize=11)
ax2.set_ylabel('Probability Density', color='white', fontsize=11)
ax2.set_title(f'Clustering Significance ({sigma_deviation:.1f}sigma)', color='white',
              fontsize=12, fontweight='bold')
ax2.legend(fontsize=9, facecolor='#1a1a2a', edgecolor='#444', labelcolor='white')

# Add p-value text
ax2.text(0.05, 0.95, f'p-value = {p_mean:.4f}\nDeviation = {sigma_deviation:.1f}sigma',
         transform=ax2.transAxes, color='#ff4444', fontsize=11, fontweight='bold',
         va='top', ha='left', bbox=dict(boxstyle='round', facecolor='#1a1a2a', edgecolor='#444', alpha=0.9))

ax2.tick_params(colors='#888')
for s in ['bottom', 'left']: ax2.spines[s].set_color('#444')
for s in ['top', 'right']: ax2.spines[s].set_visible(False)
ax2.grid(True, alpha=0.1, color='#444')

# ---- Panel 3: Pairwise separation matrix ----
ax3 = fig.add_subplot(223)
ax3.set_facecolor('#0a0a1a')

display_labels = [n.replace('\n', ' ') for n in names]
short_labels = ['AxEvil', 'HemiAsym', 'ColdSpot', 'DarkFlow', 'CMBDip', 'DESI']

im = ax3.imshow(sep_matrix, cmap='RdYlBu_r', vmin=0, vmax=90)
cbar = plt.colorbar(im, ax=ax3, shrink=0.8)
cbar.set_label('Angular Separation (deg)', color='white', fontsize=10)
cbar.ax.tick_params(colors='#888')

ax3.set_xticks(range(n))
ax3.set_yticks(range(n))
ax3.set_xticklabels(short_labels, fontsize=8, color='#aaa', rotation=45, ha='right')
ax3.set_yticklabels(short_labels, fontsize=8, color='#aaa')

# Add values
for i in range(n):
    for j in range(n):
        if i != j:
            val = sep_matrix[i, j]
            color = 'white' if val > 50 else 'black'
            ax3.text(j, i, f'{val:.0f}', ha='center', va='center', fontsize=8,
                     color=color, fontweight='bold')

ax3.set_title('Pairwise Angular Separations (deg)', color='white',
              fontsize=12, fontweight='bold')

# ---- Panel 4: Theory summary box ----
ax4 = fig.add_subplot(224)
ax4.set_facecolor('#0a0a1a')
ax4.axis('off')

theory_text = f"""ANOMALY ALIGNMENT ANALYSIS RESULTS
{'='*40}

Anomalies Tested:  {n}
Total Pairs:       {n_pairs}
Mean Separation:   {observed_mean_sep:.1f} deg
Isotropic Expect:  {expected_mean:.1f} +/- {expected_std:.1f} deg

Statistical Significance:
  Deviation: {sigma_deviation:.1f} sigma
  P-value:   {p_mean:.4f}
  Verdict:   {verdict}

Theory Prediction:
  Our model predicts anomalies should
  cluster along a preferred cosmic axis.

  If sigma > 2: Supports external suction
  If sigma > 3: Strong evidence for
                preferred direction

Closest pair: {observed_min_sep:.1f} deg
  (p = {p_min:.4f} vs random)

Next Steps:
  - Use Planck SMICA maps for precise axes
  - Include more anomaly directions
  - Cross-correlate with galaxy surveys
"""

ax4.text(0.05, 0.95, theory_text, transform=ax4.transAxes, fontsize=9,
         color='#cccccc', fontfamily='monospace', verticalalignment='top',
         bbox=dict(boxstyle='round', facecolor='#111133', edgecolor='#444', alpha=0.9))

fig.suptitle('Dimensional Pressure-Release Cosmology - CMB Anomaly Alignment Test',
             color='white', fontsize=16, fontweight='bold', y=1.01)

plt.tight_layout()
plt.savefig(os.path.join(OUT, 'cmb_anomaly_alignment.png'), dpi=200, bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
plt.savefig(os.path.join(OUT, 'cmb_anomaly_alignment.pdf'), bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
print("\nSaved: output/cmb_anomaly_alignment.png & .pdf")

# =============================================================================
# SAVE RESULTS
# =============================================================================
with open(os.path.join(OUT, 'anomaly_results.txt'), 'w', encoding='utf-8') as f:
    f.write("=" * 60 + "\n")
    f.write("CMB ANOMALY AXIS ALIGNMENT ANALYSIS\n")
    f.write("Dimensional Pressure-Release Cosmology\n")
    f.write("=" * 60 + "\n\n")

    f.write("ANOMALY DIRECTIONS (Galactic l, b):\n")
    for name, a in anomalies.items():
        n_clean = name.replace('\n', ' ')
        f.write(f"  {n_clean:<25} l={a['l']:6.1f}  b={a['b']:6.1f}  [{a['ref']}]\n")

    f.write(f"\nPAIRWISE SEPARATIONS:\n")
    for i, j in combinations(range(n), 2):
        n1 = names[i].replace('\n', ' ')
        n2 = names[j].replace('\n', ' ')
        f.write(f"  {n1} -- {n2}: {sep_matrix[i,j]:.1f} deg\n")

    f.write(f"\nSTATISTICS:\n")
    f.write(f"  Mean separation:     {observed_mean_sep:.1f} deg\n")
    f.write(f"  Isotropic expected:  {expected_mean:.1f} +/- {expected_std:.1f} deg\n")
    f.write(f"  Deviation:           {sigma_deviation:.1f} sigma\n")
    f.write(f"  P-value (mean):      {p_mean:.4f}\n")
    f.write(f"  P-value (min sep):   {p_min:.4f}\n")
    f.write(f"  Verdict:             {verdict}\n")

print("Saved: output/anomaly_results.txt")
print("\nDone.")
plt.close()
