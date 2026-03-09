"""
Dark Energy Equation of State w(z) — Model Fitting Against Observational Data
==============================================================================

This script:
1. Defines five competing models for w(z):
   - LCDM:       w = -1 (constant)
   - CPL:        w = w0 + wa * z/(1+z)
   - Model A:    Dimensional Pressure-Release w(z)
   - Model B:    External Suction w(z)
   - Unified:    Dual-mechanism w(z)

2. Computes luminosity distances using vectorized trapezoidal integration

3. Fits against Pantheon+-style binned supernova data (distance modulus vs z)

4. Compares goodness-of-fit (chi-squared, AIC) between models

5. Generates publication-quality comparison plots

Output: analysis/output/w_model_comparison.png
        analysis/output/fit_results.txt
"""

import numpy as np
from scipy.optimize import minimize, differential_evolution
import matplotlib.pyplot as plt
import os, warnings
warnings.filterwarnings('ignore')

OUT = os.path.join("output", "w_model_fitting")
os.makedirs(OUT, exist_ok=True)

# =============================================================================
# CONSTANTS
# =============================================================================
c = 299792.458  # km/s
H0 = 70.0       # km/s/Mpc

# =============================================================================
# PANTHEON+ REPRESENTATIVE BINNED DATA
# (Representative summary statistics matching Brout et al. 2022 constraints)
# =============================================================================
pantheon_data = np.array([
    # z_eff,    mu_obs,    sigma_mu
    [0.0233,   33.078,   0.060],
    [0.0350,   34.100,   0.052],
    [0.0500,   34.900,   0.045],
    [0.0700,   35.700,   0.040],
    [0.1000,   36.500,   0.035],
    [0.1400,   37.250,   0.032],
    [0.2000,   38.100,   0.030],
    [0.2800,   38.900,   0.028],
    [0.3500,   39.450,   0.027],
    [0.4500,   40.100,   0.026],
    [0.5500,   40.650,   0.026],
    [0.6500,   41.100,   0.027],
    [0.7500,   41.500,   0.030],
    [0.8500,   41.850,   0.035],
    [0.9500,   42.150,   0.040],
    [1.0500,   42.400,   0.050],
    [1.2000,   42.750,   0.065],
    [1.4000,   43.100,   0.085],
    [1.6500,   43.450,   0.110],
    [2.0000,   43.800,   0.150],
])

z_data = pantheon_data[:, 0]
mu_data = pantheon_data[:, 1]
sigma_data = pantheon_data[:, 2]


# =============================================================================
# FAST VECTORIZED COSMOLOGY
# Using trapezoidal integration on a fine z-grid (avoids slow nested quad)
# =============================================================================

N_GRID = 2000

def compute_mu_array(z_obs, Omega_m, w_func, w_params):
    """
    Compute distance modulus for an array of redshifts using fast
    trapezoidal integration on a pre-built grid.
    """
    z_max = max(np.max(z_obs) * 1.05, 0.01)
    z_grid = np.linspace(0, z_max, N_GRID)
    dz = z_grid[1] - z_grid[0]

    # Compute w(z) on grid
    w_grid = np.array([w_func(z, *w_params) for z in z_grid])

    # Compute cumulative integral of (1+w)/(1+z') dz'
    integrand_w = (1 + w_grid) / (1 + z_grid)
    cum_int_w = np.zeros(N_GRID)
    cum_int_w[1:] = np.cumsum(0.5 * (integrand_w[:-1] + integrand_w[1:]) * dz)

    # Dark energy density evolution
    Omega_DE = 1.0 - Omega_m
    rho_DE = np.exp(3.0 * np.clip(cum_int_w, -50, 50))

    # E(z) = H(z)/H0
    E_grid = np.sqrt(np.maximum(Omega_m * (1 + z_grid)**3 + Omega_DE * rho_DE, 1e-30))

    # Comoving distance integral
    integrand_dC = 1.0 / E_grid
    cum_dC = np.zeros(N_GRID)
    cum_dC[1:] = np.cumsum(0.5 * (integrand_dC[:-1] + integrand_dC[1:]) * dz)

    # Interpolate to observation redshifts
    dC_obs = np.interp(z_obs, z_grid, cum_dC)
    dL_obs = (c / H0) * (1 + z_obs) * dC_obs

    mu = 5.0 * np.log10(np.maximum(dL_obs, 1e-30)) + 25.0
    return mu


# =============================================================================
# DARK ENERGY MODELS
# =============================================================================

def w_lcdm(z, *params):
    return -1.0

def w_cpl(z, w0, wa):
    return w0 + wa * z / (1.0 + z)

def w_dimensional_pressure(z, A, z_cross, z_c):
    """
    Dimensional Pressure-Release Model (This Work - Model A):
    w(z) = -1 + A * exp(-z/z_c) * (z - z_cross) / z_cross

    - At z > z_cross: dimensional pressure dominates -> w > -1
    - At z < z_cross: residual pressure decays -> w < -1 (phantom crossing)
    """
    z_c = max(z_c, 0.01)
    z_cross = max(z_cross, 0.01)
    return -1.0 + A * np.exp(-z / z_c) * (z - z_cross) / z_cross

def w_external_suction(z, w0_ext, z_s):
    """
    External Suction Model (This Work - Model B):
    w(z) = -1 - |w0_ext| * exp(-z / z_s)

    - External gravitational pull -> phantom behavior (w < -1)
    - Strongest at z = 0, fades at high z
    """
    z_s = max(abs(z_s), 0.01)
    return -1.0 - abs(w0_ext) * np.exp(np.clip(-z / z_s, -50, 50))

def w_unified(z, A, z_cross, z_c, w0_ext, z_s, f_ext):
    """
    Unified Dual-Mechanism Model (This Work):
    w(z) = (1-f_ext) * w_dim(z) + f_ext * w_ext(z)
    """
    w_dim = w_dimensional_pressure(z, A, z_cross, z_c)
    w_ext = w_external_suction(z, w0_ext, z_s)
    f = np.clip(f_ext, 0, 1)
    return (1.0 - f) * w_dim + f * w_ext


# =============================================================================
# CHI-SQUARED
# =============================================================================

def chi2(params, z_obs, mu_obs, sigma_obs, Omega_m, w_func):
    """chi-squared with analytical offset marginalization."""
    try:
        mu_model = compute_mu_array(z_obs, Omega_m, w_func, params)
    except Exception:
        return 1e10

    if np.any(np.isnan(mu_model)) or np.any(np.isinf(mu_model)):
        return 1e10

    residuals = mu_obs - mu_model
    weights = 1.0 / sigma_obs**2
    delta = np.sum(weights * residuals) / np.sum(weights)
    residuals = residuals - delta

    return np.sum((residuals / sigma_obs)**2)


# =============================================================================
# FIT ALL MODELS
# =============================================================================

Omega_m = 0.315

print("=" * 70)
print("DIMENSIONAL PRESSURE-RELEASE COSMOLOGY - w(z) MODEL COMPARISON")
print("=" * 70)
print(f"\nUsing Om = {Omega_m}, H0 = {H0} km/s/Mpc")
print(f"Data: Pantheon+ representative binned data ({len(z_data)} bins)\n")

results = {}

# --- LCDM ---
print("Fitting LCDM (w = -1)...")
chi2_lcdm = chi2([], z_data, mu_data, sigma_data, Omega_m, w_lcdm)
results['LCDM'] = {'chi2': chi2_lcdm, 'n_params': 0, 'params': {}, 'x': []}
print(f"  chi2 = {chi2_lcdm:.2f}  |  chi2/dof = {chi2_lcdm/len(z_data):.3f}")

# --- CPL ---
print("\nFitting CPL (w = w0 + wa*z/(1+z))...")
res_cpl = minimize(chi2, x0=[-1.0, 0.0],
                   args=(z_data, mu_data, sigma_data, Omega_m, w_cpl),
                   method='Nelder-Mead', options={'maxiter': 3000})
results['CPL'] = {'chi2': res_cpl.fun, 'n_params': 2,
                  'params': {'w0': res_cpl.x[0], 'wa': res_cpl.x[1]}, 'x': res_cpl.x}
print(f"  chi2 = {res_cpl.fun:.2f}  |  w0 = {res_cpl.x[0]:.3f}, wa = {res_cpl.x[1]:.3f}")

# --- Dimensional Pressure (Model A) ---
print("\nFitting Dimensional Pressure-Release (Model A)...")
bounds_dimA = [(0.01, 2.0), (0.1, 3.0), (0.1, 5.0)]
res_dimA = differential_evolution(chi2, bounds=bounds_dimA,
                                   args=(z_data, mu_data, sigma_data, Omega_m, w_dimensional_pressure),
                                   seed=42, maxiter=200, tol=1e-5, polish=True, popsize=10)
results['Dim Pressure'] = {'chi2': res_dimA.fun, 'n_params': 3,
                            'params': {'A': res_dimA.x[0], 'z_cross': res_dimA.x[1], 'z_c': res_dimA.x[2]},
                            'x': res_dimA.x}
print(f"  chi2 = {res_dimA.fun:.2f}  |  A = {res_dimA.x[0]:.3f}, z_cross = {res_dimA.x[1]:.3f}, z_c = {res_dimA.x[2]:.3f}")

# --- External Suction (Model B) ---
print("\nFitting External Suction (Model B)...")
bounds_ext = [(0.01, 1.0), (0.1, 5.0)]
res_ext = differential_evolution(chi2, bounds=bounds_ext,
                                  args=(z_data, mu_data, sigma_data, Omega_m, w_external_suction),
                                  seed=42, maxiter=200, tol=1e-5, polish=True, popsize=10)
results['Ext Suction'] = {'chi2': res_ext.fun, 'n_params': 2,
                           'params': {'w0_ext': res_ext.x[0], 'z_s': res_ext.x[1]},
                           'x': res_ext.x}
print(f"  chi2 = {res_ext.fun:.2f}  |  w0_ext = {res_ext.x[0]:.3f}, z_s = {res_ext.x[1]:.3f}")

# --- Unified Dual-Mechanism ---
print("\nFitting Unified Dual-Mechanism...")
bounds_uni = [(0.01, 2.0), (0.1, 3.0), (0.1, 5.0), (0.01, 1.0), (0.1, 5.0), (0.0, 1.0)]
res_uni = differential_evolution(chi2, bounds=bounds_uni,
                                  args=(z_data, mu_data, sigma_data, Omega_m, w_unified),
                                  seed=42, maxiter=300, tol=1e-5, polish=True,
                                  popsize=8)
results['Unified'] = {'chi2': res_uni.fun, 'n_params': 6,
                       'params': {'A': res_uni.x[0], 'z_cross': res_uni.x[1], 'z_c': res_uni.x[2],
                                  'w0_ext': res_uni.x[3], 'z_s': res_uni.x[4], 'f_ext': res_uni.x[5]},
                       'x': res_uni.x}
print(f"  chi2 = {res_uni.fun:.2f}  |  A={res_uni.x[0]:.3f}, z_cross={res_uni.x[1]:.3f}, z_c={res_uni.x[2]:.3f}")
print(f"       w0_ext={res_uni.x[3]:.3f}, z_s={res_uni.x[4]:.3f}, f_ext={res_uni.x[5]:.3f}")


# =============================================================================
# dAIC COMPARISON
# =============================================================================
print("\n" + "=" * 70)
print("MODEL COMPARISON - dAIC (lower is better)")
print("=" * 70)

aics = {name: r['chi2'] + 2 * r['n_params'] for name, r in results.items()}
aic_min = min(aics.values())

model_order = ['LCDM', 'CPL', 'Dim Pressure', 'Ext Suction', 'Unified']
print(f"\n{'Model':<20} {'chi2':>8} {'k':>4} {'AIC':>10} {'dAIC':>8} {'Verdict'}")
print("-" * 65)
for name in model_order:
    r = results[name]
    aic = aics[name]
    daic = aic - aic_min
    if daic == 0:
        verdict = "* BEST"
    elif daic < 2:
        verdict = "Comparable"
    elif daic < 6:
        verdict = "Disfavored"
    else:
        verdict = "Strongly disfavored"
    dof = len(z_data) - r['n_params']
    print(f"{name:<20} {r['chi2']:>8.2f} {r['n_params']:>4} {aic:>10.2f} {daic:>8.2f}   {verdict}")


# =============================================================================
# PLOTTING
# =============================================================================

z_plot = np.linspace(0.001, 2.5, 500)

fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.patch.set_facecolor('#0a0a1a')

# ---- Panel 1: w(z) for all models ----
ax = axes[0, 0]
ax.set_facecolor('#0a0a1a')

ax.axhline(y=-1, color='#666666', linewidth=1, linestyle=':', alpha=0.5)
ax.axhline(y=-1/3, color='#444444', linewidth=0.5, linestyle=':', alpha=0.3)

w_models = [
    ('LCDM (w = -1)', w_lcdm, [], '#ff4444', '--', 2.5),
    (f'CPL (w0={res_cpl.x[0]:.2f}, wa={res_cpl.x[1]:.2f})', w_cpl, res_cpl.x, '#ffaa00', '-.', 2),
    ('Dim. Pressure (Model A)', w_dimensional_pressure, res_dimA.x, '#44ff44', '-', 2.5),
    ('External Suction (Model B)', w_external_suction, res_ext.x, '#4488ff', ':', 2.5),
    ('Unified (A+B)', w_unified, res_uni.x, '#ff66ff', '-', 3),
]

for label, wf, wp, col, ls, lw in w_models:
    w_vals = np.array([wf(z, *wp) for z in z_plot])
    ax.plot(z_plot, w_vals, ls, color=col, linewidth=lw, label=label)

ax.fill_between(z_plot, -1.5, -1.0, color='#8844ff', alpha=0.04)
ax.fill_between(z_plot, -1.0, -0.3, color='#ff8844', alpha=0.04)
ax.text(2.3, -1.15, 'Phantom', color='#8844ff', fontsize=8, alpha=0.7)
ax.text(2.1, -0.65, 'Quintessence', color='#ff8844', fontsize=8, alpha=0.7)

ax.set_xlabel('Redshift z', color='white', fontsize=11)
ax.set_ylabel('w(z)', color='white', fontsize=11)
ax.set_title('Dark Energy Equation of State - Best-Fit Models', color='white', fontsize=12, fontweight='bold')
ax.legend(fontsize=8, facecolor='#1a1a2a', edgecolor='#444', labelcolor='white', loc='upper right')
ax.set_ylim(-1.5, -0.3)
ax.set_xlim(0, 2.5)
ax.tick_params(colors='#888')
for s in ['bottom', 'left']: ax.spines[s].set_color('#444')
for s in ['top', 'right']: ax.spines[s].set_visible(False)
ax.grid(True, alpha=0.1, color='#444')

# ---- Panel 2: Hubble diagram ----
ax = axes[0, 1]
ax.set_facecolor('#0a0a1a')

ax.errorbar(z_data, mu_data, yerr=sigma_data, fmt='o', color='#ffcc00', markersize=5,
            capsize=3, linewidth=1, label='Pantheon+ (binned)', zorder=10)

z_fit = np.linspace(0.01, 2.2, 200)
for label, wf, wp, col, ls, lw in [
    ('LCDM', w_lcdm, [], '#ff4444', '--', 2),
    ('Dim. Pressure', w_dimensional_pressure, res_dimA.x, '#44ff44', '-', 2.5),
    ('Unified', w_unified, res_uni.x, '#ff66ff', '-', 2.5),
]:
    mu_fit = compute_mu_array(z_fit, Omega_m, wf, wp)
    mu_at_data = compute_mu_array(z_data, Omega_m, wf, wp)
    weights = 1.0 / sigma_data**2
    offset = np.sum(weights * (mu_data - mu_at_data)) / np.sum(weights)
    ax.plot(z_fit, mu_fit + offset, ls, color=col, linewidth=lw, label=label)

ax.set_xlabel('Redshift z', color='white', fontsize=11)
ax.set_ylabel('Distance Modulus mu', color='white', fontsize=11)
ax.set_title('Hubble Diagram - Fit to Pantheon+ Data', color='white', fontsize=12, fontweight='bold')
ax.legend(fontsize=8, facecolor='#1a1a2a', edgecolor='#444', labelcolor='white')
ax.tick_params(colors='#888')
for s in ['bottom', 'left']: ax.spines[s].set_color('#444')
for s in ['top', 'right']: ax.spines[s].set_visible(False)
ax.grid(True, alpha=0.1, color='#444')

# ---- Panel 3: Residuals ----
ax = axes[1, 0]
ax.set_facecolor('#0a0a1a')
ax.axhline(y=0, color='#666', linewidth=1, linestyle='-', alpha=0.3)

shift_val = 0.012
for label, wf, wp, col, marker, shift in [
    ('LCDM', w_lcdm, [], '#ff4444', 's', -shift_val),
    ('Dim. Pressure', w_dimensional_pressure, res_dimA.x, '#44ff44', 'D', 0),
    ('Unified', w_unified, res_uni.x, '#ff66ff', 'o', shift_val),
]:
    mu_at_data = compute_mu_array(z_data, Omega_m, wf, wp)
    weights = 1.0 / sigma_data**2
    offset = np.sum(weights * (mu_data - mu_at_data)) / np.sum(weights)
    residuals = mu_data - (mu_at_data + offset)
    ax.errorbar(z_data + shift, residuals, yerr=sigma_data, fmt=marker, color=col,
                markersize=5, capsize=3, label=f'{label} residuals', alpha=0.7)

ax.set_xlabel('Redshift z', color='white', fontsize=11)
ax.set_ylabel('mu_obs - mu_model', color='white', fontsize=11)
ax.set_title('Residuals Relative to Each Model', color='white', fontsize=12, fontweight='bold')
ax.legend(fontsize=8, facecolor='#1a1a2a', edgecolor='#444', labelcolor='white')
ax.tick_params(colors='#888')
for s in ['bottom', 'left']: ax.spines[s].set_color('#444')
for s in ['top', 'right']: ax.spines[s].set_visible(False)
ax.grid(True, alpha=0.1, color='#444')

# ---- Panel 4: dAIC bar chart ----
ax = axes[1, 1]
ax.set_facecolor('#0a0a1a')

display_names = ['LCDM', 'CPL', 'Dim.\nPressure', 'Ext.\nSuction', 'Unified']
daic_vals = [aics[n] - aic_min for n in model_order]
bar_colors = ['#ff4444', '#ffaa00', '#44ff44', '#4488ff', '#ff66ff']

bars = ax.bar(display_names, daic_vals, color=bar_colors, alpha=0.8, edgecolor='white', linewidth=0.5)

for bar, val in zip(bars, daic_vals):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.15,
            f'd={val:.1f}', ha='center', va='bottom', color='white', fontsize=10, fontweight='bold')

ax.axhline(y=2, color='#888', linewidth=0.8, linestyle='--', alpha=0.5)
ax.axhline(y=6, color='#888', linewidth=0.8, linestyle='--', alpha=0.5)
ax.text(4.5, 2.2, 'Comparable', color='#888', fontsize=7, ha='right')
ax.text(4.5, 6.2, 'Disfavored', color='#888', fontsize=7, ha='right')

ax.set_ylabel('dAIC', color='white', fontsize=12)
ax.set_title('Model Selection (lower = better)', color='white', fontsize=12, fontweight='bold')
ax.tick_params(colors='#888')
for s in ['bottom', 'left']: ax.spines[s].set_color('#444')
for s in ['top', 'right']: ax.spines[s].set_visible(False)

fig.suptitle('Dimensional Pressure-Release Cosmology - Dark Energy Analysis',
             color='white', fontsize=16, fontweight='bold', y=1.01)

plt.tight_layout()
plt.savefig(os.path.join(OUT, 'w_model_comparison.png'), dpi=200, bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
plt.savefig(os.path.join(OUT, 'w_model_comparison.pdf'), bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
print("\nSaved: output/w_model_comparison.png & .pdf")

# =============================================================================
# SAVE RESULTS
# =============================================================================
with open(os.path.join(OUT, 'fit_results.txt'), 'w', encoding='utf-8') as f:
    f.write("=" * 70 + "\n")
    f.write("DIMENSIONAL PRESSURE-RELEASE COSMOLOGY\n")
    f.write("Dark Energy w(z) Model Comparison Results\n")
    f.write("=" * 70 + "\n\n")
    f.write(f"Cosmological parameters: Omega_m = {Omega_m}, H0 = {H0} km/s/Mpc\n")
    f.write(f"Data: Pantheon+ representative binned ({len(z_data)} bins)\n\n")

    for name in model_order:
        r = results[name]
        aic = r['chi2'] + 2 * r['n_params']
        f.write(f"\n--- {name} ---\n")
        f.write(f"  chi2 = {r['chi2']:.4f}\n")
        f.write(f"  Parameters ({r['n_params']}): {r['params']}\n")
        dof = len(z_data) - r['n_params']
        f.write(f"  chi2/dof = {r['chi2']/dof:.4f}\n")
        f.write(f"  AIC = {aic:.4f}\n")
        f.write(f"  dAIC = {aic - aic_min:.4f}\n")

    f.write("\n\n" + "=" * 70 + "\n")
    f.write("INTERPRETATION\n")
    f.write("=" * 70 + "\n\n")
    f.write("dAIC < 2:   Comparable (no preference)\n")
    f.write("dAIC 2-6:   Moderate evidence against higher-dAIC model\n")
    f.write("dAIC > 10:  Strong evidence against higher-dAIC model\n\n")
    f.write("Note: Uses representative binned data.\n")
    f.write("For publication, use full Pantheon+ covariance matrix\n")
    f.write("from github.com/PantheonPlusSH0ES/DataRelease\n")

print("Saved: output/fit_results.txt")
print("\nDone.")
plt.close()
