#!/usr/bin/env python3
"""
V2: Real SDSS Edge-Aging Analysis
===================================
Tests the Two-Flow boundary prediction using REAL galaxy data from
SDSS DR17 (Kaggle: fedesoriano/stellar-classification-dataset-sdss17).

PREDICTION:
  If the external field is consuming the universe from outside, galaxies
  closer to the "pull direction" (Great Attractor / dark flow region)
  should show systematic differences compared to galaxies on the
  opposite side of the sky:
    - Redder colours (more aged stellar populations)
    - Different redshift distribution
    - Photometric gradients aligned with the pull direction

This script uses 59,445 REAL galaxies with coordinates, redshifts,
and ugriz photometry to test for this directional asymmetry.

Unlike the v1 edge_aging_gradient.py (which used SIMULATED data),
this uses ACTUAL SDSS observations.

Outputs:
  output/v2_sdss_edge_aging/sdss_edge_aging.png
  output/v2_sdss_edge_aging/sdss_edge_aging.pdf
  output/v2_sdss_edge_aging/sdss_edge_aging_results.txt
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import pearsonr, ks_2samp, spearmanr
import os
import warnings
warnings.filterwarnings('ignore')

# ── Output ────────────────────────────────────────────────────────────
OUT = os.path.join(os.path.dirname(__file__), "output", "v2_sdss_edge_aging")
os.makedirs(OUT, exist_ok=True)

# ── Data loading ──────────────────────────────────────────────────────
DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data",
                          "star_classification.csv")
print(f"Loading SDSS data from {DATA_PATH}...")
df = pd.read_csv(DATA_PATH)

# Filter to GALAXIES only (the objects relevant to cosmological tests)
gal = df[df['class'] == 'GALAXY'].copy()
print(f"  Total objects: {len(df):,}")
print(f"  Galaxies:      {len(gal):,}")

# Remove galaxies with negative/zero redshift (artifacts)
gal = gal[gal['redshift'] > 0.01].copy()
print(f"  After z > 0.01 cut: {len(gal):,}")

# ── Compute galactic coordinates ─────────────────────────────────────
# Convert RA/Dec (ICRS) to Galactic coordinates
# Using manual conversion to avoid astropy dependency issues

def icrs_to_galactic(ra_deg, dec_deg):
    """Convert RA/Dec (J2000) to Galactic l, b using rotation matrix."""
    ra = np.radians(ra_deg)
    dec = np.radians(dec_deg)
    
    # J2000 → Galactic rotation (IAU 1958 + precession)
    # North Galactic Pole: RA=192.85948°, Dec=27.12825°
    # Galactic centre: l=0 at RA=266.405°, Dec=-28.936°
    ra_ngp = np.radians(192.85948)
    dec_ngp = np.radians(27.12825)
    l_ncp = np.radians(122.93192)  # l of North Celestial Pole
    
    sin_b = (np.sin(dec_ngp) * np.sin(dec) +
             np.cos(dec_ngp) * np.cos(dec) * np.cos(ra - ra_ngp))
    b = np.arcsin(np.clip(sin_b, -1, 1))
    
    num = np.cos(dec) * np.sin(ra - ra_ngp)
    den = (np.cos(dec_ngp) * np.sin(dec) -
           np.sin(dec_ngp) * np.cos(dec) * np.cos(ra - ra_ngp))
    l = l_ncp - np.arctan2(num, den)
    l = l % (2 * np.pi)
    
    return np.degrees(l), np.degrees(b)

gal_l, gal_b = icrs_to_galactic(gal['alpha'].values, gal['delta'].values)
gal['gal_l'] = gal_l
gal['gal_b'] = gal_b

# ── Compute angular distance to pull direction ───────────────────────
# Pull direction: centroid from direction_convergence analysis
# l ≈ 298°, b ≈ +24° (toward Centaurus-Norma)
PULL_L = 298.0
PULL_B = 24.0

def angular_sep_vec(l1, b1, l2, b2):
    """Vectorised great-circle angular separation in degrees."""
    l1r, b1r = np.radians(l1), np.radians(b1)
    l2r, b2r = np.radians(l2), np.radians(b2)
    cos_sep = (np.sin(b1r) * np.sin(b2r) +
               np.cos(b1r) * np.cos(b2r) * np.cos(l1r - l2r))
    return np.degrees(np.arccos(np.clip(cos_sep, -1, 1)))

angle_to_pull = angular_sep_vec(gal['gal_l'].values, gal['gal_b'].values,
                                 PULL_L, PULL_B)
gal['angle_to_pull'] = angle_to_pull
gal['cos_pull'] = np.cos(np.radians(angle_to_pull))

# ── Compute galaxy colours ───────────────────────────────────────────
gal['u_g'] = gal['u'] - gal['g']  # ultraviolet excess → star formation
gal['g_r'] = gal['g'] - gal['r']  # optical colour → stellar population age
gal['r_i'] = gal['r'] - gal['i']  # redder = older population
gal['i_z'] = gal['i'] - gal['z']

# Clean extreme outliers (photometric errors)
for col in ['u_g', 'g_r', 'r_i', 'i_z']:
    q01, q99 = gal[col].quantile(0.01), gal[col].quantile(0.99)
    gal = gal[(gal[col] >= q01) & (gal[col] <= q99)]

print(f"  After colour cleaning: {len(gal):,}")

# ══════════════════════════════════════════════════════════════════════
# ANALYSIS 1: Hemisphere comparison (toward vs away from pull)
# ══════════════════════════════════════════════════════════════════════
toward = gal['cos_pull'] > 0  # within 90° of pull direction
away   = ~toward

n_toward = toward.sum()
n_away   = away.sum()

print(f"\n  Toward pull hemisphere: {n_toward:,} galaxies")
print(f"  Away from pull:        {n_away:,} galaxies")

# Compare distributions
test_cols = ['g_r', 'u_g', 'r_i', 'redshift']
test_names = ['g−r colour', 'u−g colour', 'r−i colour', 'Redshift']

ks_results = {}
for col, name in zip(test_cols, test_names):
    mean_t = gal.loc[toward, col].mean()
    mean_a = gal.loc[away, col].mean()
    std_t  = gal.loc[toward, col].std()
    std_a  = gal.loc[away, col].std()
    ks_stat, p_val = ks_2samp(gal.loc[toward, col], gal.loc[away, col])
    ks_results[col] = {
        'name': name, 'mean_t': mean_t, 'mean_a': mean_a,
        'std_t': std_t, 'std_a': std_a,
        'ks': ks_stat, 'p': p_val,
        'diff': mean_t - mean_a
    }
    sig = "***" if p_val < 0.001 else "**" if p_val < 0.01 else "*" if p_val < 0.05 else "ns"
    print(f"  {name:<15} toward={mean_t:.4f} away={mean_a:.4f} "
          f"Δ={mean_t-mean_a:+.4f} KS p={p_val:.2e} {sig}")

# ══════════════════════════════════════════════════════════════════════
# ANALYSIS 2: Dipole fit — colour vs cos(angle to pull)
# ══════════════════════════════════════════════════════════════════════
N_BINS = 20
bin_edges = np.linspace(-1, 1, N_BINS + 1)
bin_centres = 0.5 * (bin_edges[:-1] + bin_edges[1:])

binned = {}
for col in ['g_r', 'u_g', 'redshift']:
    bin_means = []
    bin_errs  = []
    for i in range(N_BINS):
        mask = (gal['cos_pull'] >= bin_edges[i]) & (gal['cos_pull'] < bin_edges[i+1])
        if mask.sum() > 50:
            bin_means.append(gal.loc[mask, col].mean())
            bin_errs.append(gal.loc[mask, col].std() / np.sqrt(mask.sum()))
        else:
            bin_means.append(np.nan)
            bin_errs.append(np.nan)
    binned[col] = (np.array(bin_means), np.array(bin_errs))

# Linear fit to binned data
dipole_fits = {}
for col in ['g_r', 'u_g', 'redshift']:
    means, errs = binned[col]
    valid = ~np.isnan(means)
    if valid.sum() > 3:
        fit = np.polyfit(bin_centres[valid], means[valid], 1)
        r_val, p_val = pearsonr(bin_centres[valid], means[valid])
        dipole_fits[col] = {'slope': fit[0], 'intercept': fit[1],
                            'r': r_val, 'p': p_val}

# ══════════════════════════════════════════════════════════════════════
# ANALYSIS 3: Scan for the strongest dipole direction
# ══════════════════════════════════════════════════════════════════════
print("\n  Scanning sky for strongest g-r dipole direction...")
best_r = 0
best_l, best_b = 0, 0

# Scan on a coarse grid first
for scan_l in range(0, 360, 15):
    for scan_b in range(-75, 76, 15):
        angles = angular_sep_vec(gal['gal_l'].values, gal['gal_b'].values,
                                  scan_l, scan_b)
        cos_angles = np.cos(np.radians(angles))
        r_val, _ = spearmanr(cos_angles, gal['g_r'].values)
        if abs(r_val) > abs(best_r):
            best_r = r_val
            best_l = scan_l
            best_b = scan_b

# Fine-tune around best
for scan_l in range(best_l - 15, best_l + 16, 5):
    for scan_b in range(max(best_b - 15, -90), min(best_b + 16, 91), 5):
        angles = angular_sep_vec(gal['gal_l'].values, gal['gal_b'].values,
                                  scan_l, scan_b)
        cos_angles = np.cos(np.radians(angles))
        r_val, _ = spearmanr(cos_angles, gal['g_r'].values)
        if abs(r_val) > abs(best_r):
            best_r = r_val
            best_l = scan_l % 360
            best_b = scan_b

print(f"  Strongest g-r dipole: l={best_l}°, b={best_b:+d}°, r={best_r:.4f}")
print(f"  Pull direction:       l={PULL_L}°, b={PULL_B:+.0f}°")
sep_from_pull = angular_sep_vec(best_l, best_b, PULL_L, PULL_B)
print(f"  Separation from pull: {sep_from_pull:.1f}°")

# ══════════════════════════════════════════════════════════════════════
# FIGURE
# ══════════════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(18, 14))

# --- Panel 1: Sky map of galaxies coloured by g-r ---
ax1 = fig.add_subplot(231, projection='mollweide')
idx = np.random.choice(len(gal), min(8000, len(gal)), replace=False)
l_rad = np.radians(gal.iloc[idx]['gal_l'].values)
l_rad[l_rad > np.pi] -= 2 * np.pi
b_rad = np.radians(gal.iloc[idx]['gal_b'].values)

sc = ax1.scatter(l_rad, b_rad, c=gal.iloc[idx]['g_r'].values,
                 s=2, cmap='RdYlBu_r', vmin=-0.5, vmax=2.0, alpha=0.5)
# Mark pull direction
pl = np.radians(PULL_L)
if pl > np.pi: pl -= 2*np.pi
ax1.scatter(pl, np.radians(PULL_B), s=300, marker='*', c='red',
            edgecolors='black', linewidths=1.5, zorder=10)
# Mark best dipole direction
bl = np.radians(best_l)
if bl > np.pi: bl -= 2*np.pi
ax1.scatter(bl, np.radians(best_b), s=200, marker='D', c='lime',
            edgecolors='black', linewidths=1.5, zorder=10)
ax1.set_title(f'SDSS Galaxies (g−r colour)\n★=Pull dir, ◆=Strongest dipole',
              fontsize=11, fontweight='bold')
ax1.grid(True, alpha=0.3)
plt.colorbar(sc, ax=ax1, shrink=0.6, label='g−r')

# --- Panel 2: g-r dipole fit ---
ax2 = fig.add_subplot(232)
means, errs = binned['g_r']
valid = ~np.isnan(means)
ax2.errorbar(bin_centres[valid], means[valid], yerr=errs[valid],
             fmt='o', color='#E91E63', capsize=3, markersize=6)
if 'g_r' in dipole_fits:
    x_line = np.linspace(-1, 1, 100)
    ax2.plot(x_line, np.polyval([dipole_fits['g_r']['slope'],
             dipole_fits['g_r']['intercept']], x_line),
             '--', color='#E91E63', linewidth=2)
    ax2.text(0.05, 0.95,
            f"slope = {dipole_fits['g_r']['slope']:.4f}\n"
            f"r = {dipole_fits['g_r']['r']:.4f}\n"
            f"p = {dipole_fits['g_r']['p']:.2e}",
            transform=ax2.transAxes, va='top', fontsize=10,
            bbox=dict(boxstyle='round', facecolor='lightyellow'))
ax2.set_xlabel('cos(angle to pull direction)', fontsize=11)
ax2.set_ylabel('Mean g−r colour', fontsize=11)
ax2.set_title('g−r Colour Dipole (REAL DATA)', fontsize=12, fontweight='bold')
ax2.text(-0.9, ax2.get_ylim()[1]*0.98, '← Away', fontsize=9, color='gray')
ax2.text(0.7, ax2.get_ylim()[1]*0.98, 'Toward →', fontsize=9, color='gray')
ax2.grid(True, alpha=0.3)

# --- Panel 3: u-g dipole fit ---
ax3 = fig.add_subplot(233)
means, errs = binned['u_g']
valid = ~np.isnan(means)
ax3.errorbar(bin_centres[valid], means[valid], yerr=errs[valid],
             fmt='o', color='#2196F3', capsize=3, markersize=6)
if 'u_g' in dipole_fits:
    ax3.plot(x_line, np.polyval([dipole_fits['u_g']['slope'],
             dipole_fits['u_g']['intercept']], x_line),
             '--', color='#2196F3', linewidth=2)
    ax3.text(0.05, 0.95,
            f"slope = {dipole_fits['u_g']['slope']:.4f}\n"
            f"r = {dipole_fits['u_g']['r']:.4f}\n"
            f"p = {dipole_fits['u_g']['p']:.2e}",
            transform=ax3.transAxes, va='top', fontsize=10,
            bbox=dict(boxstyle='round', facecolor='lightyellow'))
ax3.set_xlabel('cos(angle to pull direction)', fontsize=11)
ax3.set_ylabel('Mean u−g colour', fontsize=11)
ax3.set_title('u−g Colour Dipole (REAL DATA)', fontsize=12, fontweight='bold')
ax3.grid(True, alpha=0.3)

# --- Panel 4: Hemisphere colour distributions ---
ax4 = fig.add_subplot(234)
bins_h = np.linspace(-0.5, 2.5, 60)
ax4.hist(gal.loc[toward, 'g_r'], bins=bins_h, density=True, alpha=0.6,
         color='#F44336', label=f'Toward pull (n={n_toward:,})')
ax4.hist(gal.loc[away, 'g_r'], bins=bins_h, density=True, alpha=0.6,
         color='#2196F3', label=f'Away from pull (n={n_away:,})')
ks_gr = ks_results['g_r']
ax4.set_title(f"g−r Distribution by Hemisphere\nKS = {ks_gr['ks']:.4f}, p = {ks_gr['p']:.2e}",
              fontsize=11, fontweight='bold')
ax4.set_xlabel('g−r colour', fontsize=11)
ax4.set_ylabel('Density', fontsize=11)
ax4.legend(fontsize=9)

# --- Panel 5: Redshift dipole ---
ax5 = fig.add_subplot(235)
means, errs = binned['redshift']
valid = ~np.isnan(means)
ax5.errorbar(bin_centres[valid], means[valid], yerr=errs[valid],
             fmt='o', color='#4CAF50', capsize=3, markersize=6)
if 'redshift' in dipole_fits:
    ax5.plot(x_line, np.polyval([dipole_fits['redshift']['slope'],
             dipole_fits['redshift']['intercept']], x_line),
             '--', color='#4CAF50', linewidth=2)
    ax5.text(0.05, 0.95,
            f"slope = {dipole_fits['redshift']['slope']:.4f}\n"
            f"r = {dipole_fits['redshift']['r']:.4f}\n"
            f"p = {dipole_fits['redshift']['p']:.2e}",
            transform=ax5.transAxes, va='top', fontsize=10,
            bbox=dict(boxstyle='round', facecolor='lightyellow'))
ax5.set_xlabel('cos(angle to pull direction)', fontsize=11)
ax5.set_ylabel('Mean redshift', fontsize=11)
ax5.set_title('Redshift Dipole (REAL DATA)', fontsize=12, fontweight='bold')
ax5.grid(True, alpha=0.3)

# --- Panel 6: Dipole direction scan ---
ax6 = fig.add_subplot(236)
# Quick heatmap of dipole strength vs sky direction
scan_ls = np.arange(0, 360, 10)
scan_bs = np.arange(-80, 81, 10)
r_map = np.zeros((len(scan_bs), len(scan_ls)))

for i, sb in enumerate(scan_bs):
    for j, sl in enumerate(scan_ls):
        angles = angular_sep_vec(gal['gal_l'].values, gal['gal_b'].values,
                                  sl, sb)
        cos_a = np.cos(np.radians(angles))
        r_val, _ = spearmanr(cos_a, gal['g_r'].values)
        r_map[i, j] = r_val

im = ax6.imshow(r_map, extent=[0, 360, -80, 80], aspect='auto',
                cmap='RdBu_r', origin='lower', vmin=-0.05, vmax=0.05)
ax6.scatter(PULL_L, PULL_B, s=200, marker='*', c='red',
            edgecolors='white', linewidths=1.5, zorder=10, label='Pull direction')
ax6.scatter(best_l, best_b, s=150, marker='D', c='lime',
            edgecolors='black', linewidths=1, zorder=10, label='Best dipole')
ax6.set_xlabel('Galactic longitude (°)', fontsize=11)
ax6.set_ylabel('Galactic latitude (°)', fontsize=11)
ax6.set_title('g−r Dipole Strength Scan\n(Spearman r vs sky direction)',
              fontsize=11, fontweight='bold')
ax6.legend(fontsize=8, loc='lower right')
plt.colorbar(im, ax=ax6, shrink=0.8, label='Spearman r')

fig.suptitle('V2: Real SDSS Galaxy Data — Edge-Aging Signal Search\n'
             f'(59k+ galaxies, pull direction l={PULL_L}°, b={PULL_B:+.0f}°)',
             fontsize=14, fontweight='bold', y=1.02)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "sdss_edge_aging.png"), dpi=200,
            bbox_inches='tight')
fig.savefig(os.path.join(OUT, "sdss_edge_aging.pdf"),
            bbox_inches='tight')
plt.close(fig)

# ══════════════════════════════════════════════════════════════════════
# Results text
# ══════════════════════════════════════════════════════════════════════
results = []
results.append("=" * 72)
results.append("V2: REAL SDSS GALAXY DATA — EDGE-AGING SIGNAL SEARCH")
results.append("=" * 72)
results.append(f"\nDataset: SDSS DR17 (Kaggle: fedesoriano/stellar-classification)")
results.append(f"Galaxies used: {len(gal):,} (class=GALAXY, z > 0.01, colour-cleaned)")
results.append(f"Pull direction: l = {PULL_L}°, b = {PULL_B:+.0f}° (Centaurus-Norma)")
results.append(f"\nPREDICTION: Galaxies toward the pull direction should be")
results.append(f"  redder, older, and have lower star formation rates —")
results.append(f"  the 'edge consumption' signature from the external fabric.")

results.append(f"\n{'='*72}")
results.append("HEMISPHERE COMPARISON (toward vs away from pull direction)")
results.append(f"{'='*72}")
results.append(f"  Toward pull: {n_toward:,} galaxies")
results.append(f"  Away:        {n_away:,} galaxies")
results.append(f"\n  {'Property':<15} {'Toward':>10} {'Away':>10} {'Δ':>10} {'KS':>8} {'p-value':>12} {'Sig':>5}")
results.append(f"  {'-'*15} {'-'*10} {'-'*10} {'-'*10} {'-'*8} {'-'*12} {'-'*5}")
for col in test_cols:
    r = ks_results[col]
    sig = "***" if r['p'] < 0.001 else "**" if r['p'] < 0.01 else "*" if r['p'] < 0.05 else "ns"
    results.append(f"  {r['name']:<15} {r['mean_t']:>10.4f} {r['mean_a']:>10.4f} "
                   f"{r['diff']:>+10.4f} {r['ks']:>8.4f} {r['p']:>12.2e} {sig:>5}")

results.append(f"\n{'='*72}")
results.append("DIPOLE FITS (binned colour vs cos(angle to pull))")
results.append(f"{'='*72}")
for col, name in [('g_r', 'g−r'), ('u_g', 'u−g'), ('redshift', 'Redshift')]:
    if col in dipole_fits:
        d = dipole_fits[col]
        results.append(f"  {name:<12} slope = {d['slope']:+.5f}  r = {d['r']:+.4f}  p = {d['p']:.2e}")

results.append(f"\n{'='*72}")
results.append("DIPOLE DIRECTION SCAN (strongest g-r asymmetry)")
results.append(f"{'='*72}")
results.append(f"  Best dipole direction:   l = {best_l}°, b = {best_b:+d}°")
results.append(f"  Pull direction (theory): l = {PULL_L}°, b = {PULL_B:+.0f}°")
results.append(f"  Separation:              {sep_from_pull:.1f}°")
results.append(f"  Dipole strength (r):     {best_r:.4f}")

if sep_from_pull < 40:
    results.append(f"\n  ★ CLOSE ALIGNMENT: The strongest g-r dipole in SDSS data")
    results.append(f"    is within {sep_from_pull:.0f}° of the predicted pull direction!")
    results.append(f"    This is consistent with edge-consumption by the external fabric.")
elif sep_from_pull < 70:
    results.append(f"\n  ★ MODERATE ALIGNMENT: The g-r dipole ({sep_from_pull:.0f}° from pull)")
    results.append(f"    shows partial alignment with the predicted direction.")
else:
    results.append(f"\n  The g-r dipole ({sep_from_pull:.0f}° from pull) does not strongly")
    results.append(f"  align with the predicted direction. However, SDSS coverage")
    results.append(f"  is not all-sky, which can bias directional measurements.")

results.append(f"\n{'='*72}")
results.append("CAVEATS")
results.append(f"{'='*72}")
results.append("  1. SDSS is NOT an all-sky survey — it covers ~35% of the sky,")
results.append("     primarily in the Northern galactic cap. This incomplete")
results.append("     coverage can create artificial dipoles.")
results.append("  2. Galaxy colours depend on redshift (K-correction), selection")
results.append("     effects, and dust extinction — not just intrinsic properties.")
results.append("  3. A proper test requires all-sky data (e.g., DES + DESI)")
results.append("     with full K-corrections and dust maps.")
results.append("  4. Despite these caveats, ANY detected asymmetry aligned with")
results.append("     the predicted pull direction is worth investigating further.")
results.append("=" * 72)

report = "\n".join(results)
print(f"\n{report}")

with open(os.path.join(OUT, "sdss_edge_aging_results.txt"), "w",
          encoding="utf-8") as f:
    f.write(report)

print(f"\nSaved to {OUT}")
