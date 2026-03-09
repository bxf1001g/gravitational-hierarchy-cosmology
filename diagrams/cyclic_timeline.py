"""
Cyclic Timeline Diagram
Expansion → Dimensional Collapse → Singularity → Re-expansion → Repeat

Shows dimensional collapse/expansion cycles with Kalpa parallel timescales.
Output: diagrams/output/cyclic_timeline.png
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import os

os.makedirs("output", exist_ok=True)

fig, (ax_main, ax_dim) = plt.subplots(2, 1, figsize=(18, 10),
                                        gridspec_kw={'height_ratios': [3, 1]})
fig.patch.set_facecolor('#0a0a1a')

# ===== Main panel: Cyclic expansion/contraction =====
ax_main.set_facecolor('#0a0a1a')
ax_main.set_xlim(0, 20)
ax_main.set_ylim(-1.5, 5)

# Generate cyclic universe scale factor
t = np.linspace(0, 20, 1000)
# Three complete cycles
period = 6.667
a = np.abs(np.sin(np.pi * t / period)) ** 0.6 * 3.5 + 0.1

# Color gradient: red at minima (singularity), blue at maxima (expansion)
for i in range(len(t) - 1):
    progress = (a[i] - 0.1) / 3.5
    r = 1.0 - 0.7 * progress
    g = 0.2 + 0.3 * progress
    b = 0.1 + 0.8 * progress
    ax_main.plot([t[i], t[i+1]], [a[i], a[i+1]], color=(r, g, b), linewidth=3)

# Singularity points
singularity_times = [0, period, 2 * period, 3 * period]
for st in singularity_times:
    if st <= 20:
        # Glow at singularity
        for r in np.linspace(0.5, 0.05, 10):
            alpha = 0.05 + 0.15 * (1 - r / 0.5)
            circle = plt.Circle((st, 0.1), r, fill=True, color='#ff2200', alpha=alpha)
            ax_main.add_patch(circle)
        ax_main.plot(st, 0.1, 'o', color='white', markersize=6, zorder=10)

# Max expansion points
max_times = [period / 2, 3 * period / 2, 5 * period / 2]
for mt in max_times:
    if mt <= 20:
        ax_main.plot(mt, 3.6, 'o', color='#4488ff', markersize=8, zorder=10)
        ax_main.text(mt, 4.0, 'Maximum\nExpansion', color='#4488ff', fontsize=7,
                      ha='center', fontweight='bold')

# Cycle labels
cycle_centers = [period / 2, 3 * period / 2, 5 * period / 2]
cycle_names = ['CYCLE 1\n(Previous Aeon)', 'CYCLE 2\n(Our Universe)', 'CYCLE 3\n(Next Aeon)']
for center, name in zip(cycle_centers, cycle_names):
    if center <= 20:
        ax_main.text(center, 4.7, name, color='#ffcc00', fontsize=10,
                      ha='center', fontweight='bold')

# Singularity labels
for i, st in enumerate(singularity_times):
    if st > 0 and st < 20:
        label = 'BIG BANG\n/ BOUNCE' if i > 0 else ''
        ax_main.text(st, -0.5, label, color='#ff4444', fontsize=7,
                      ha='center', fontweight='bold')

# Phase labels with arrows
# Expansion phase
ax_main.annotate('EXPANSION →', xy=(4.5, 2.5), color='#44ff44', fontsize=9,
                  fontweight='bold', ha='center',
                  bbox=dict(boxstyle='round,pad=0.3', facecolor='#0a0a1a',
                            edgecolor='#44ff44', alpha=0.8))

# Contraction phase
ax_main.annotate('← CONTRACTION', xy=(5.5, 1.5), color='#ff8844', fontsize=9,
                  fontweight='bold', ha='center',
                  bbox=dict(boxstyle='round,pad=0.3', facecolor='#0a0a1a',
                            edgecolor='#ff8844', alpha=0.8))

# Vedic parallel annotation
vedic_box = (
    "VEDIC PARALLEL\n"
    "━━━━━━━━━━━━━━\n"
    "Kalpa (Day of Brahma)\n"
    "= 4.32 billion years\n\n"
    "Pralaya (Night of Brahma)\n"
    "= cosmic dissolution\n\n"
    "Life of Brahma\n"
    "= 311.04 trillion years\n"
    "≈ full cyclic period"
)
ax_main.text(17.5, 3.2, vedic_box, color='#ffaa00', fontsize=7,
              ha='center', va='center', fontfamily='monospace',
              bbox=dict(boxstyle='round,pad=0.5', facecolor='#1a1a0a',
                        edgecolor='#ffaa00', alpha=0.9, linewidth=1.5))

# Axes
ax_main.set_ylabel('Scale Factor a(t)', color='white', fontsize=12, fontweight='bold')
ax_main.set_xlabel('', fontsize=1)
ax_main.tick_params(colors='#666666', labelsize=8)
ax_main.spines['bottom'].set_color('#333333')
ax_main.spines['left'].set_color('#333333')
ax_main.spines['top'].set_visible(False)
ax_main.spines['right'].set_visible(False)

# ===== Bottom panel: Dimensional state =====
ax_dim.set_facecolor('#0a0a1a')
ax_dim.set_xlim(0, 20)
ax_dim.set_ylim(-0.5, 5.5)

# Dimensional state over time (discrete steps during transitions,
# matching the expansion curve above)
# For each cycle: 0D → 1D → 2D → 3D → 4D during expansion, then 4D → 3D → 2D → 1D → 0D during collapse

for cycle_start in [0, period, 2 * period]:
    if cycle_start > 20:
        break
    half = period / 2

    # Expansion phase: step up through dimensions
    dim_times_up = [cycle_start, cycle_start + half * 0.05, cycle_start + half * 0.1,
                    cycle_start + half * 0.2, cycle_start + half * 0.4]
    dim_values_up = [0, 1, 2, 3, 4]

    # Hold at 4D during most of the cycle
    dim_times_hold = [cycle_start + half * 0.4, cycle_start + half * 1.6]
    dim_values_hold = [4, 4]

    # Contraction phase: step down through dimensions
    dim_times_down = [cycle_start + half * 1.6, cycle_start + half * 1.8,
                      cycle_start + half * 1.9, cycle_start + half * 1.95,
                      cycle_start + period]
    dim_values_down = [4, 3, 2, 1, 0]

    all_times = dim_times_up + dim_times_hold[1:] + dim_times_down[1:]
    all_dims = dim_values_up + dim_values_hold[1:] + dim_values_down[1:]

    # Filter to range
    filtered = [(t, d) for t, d in zip(all_times, all_dims) if t <= 20]
    if filtered:
        ft, fd = zip(*filtered)
        # Color by dimension
        dim_colors = ['#ff4444', '#ff8800', '#ffcc00', '#44ff44', '#4488ff']
        for i in range(len(ft) - 1):
            color = dim_colors[min(int(fd[i]), 4)]
            ax_dim.plot([ft[i], ft[i+1]], [fd[i], fd[i+1]], color=color,
                         linewidth=3, solid_capstyle='round')
            # Horizontal hold lines
            if fd[i] == fd[i+1]:
                ax_dim.plot([ft[i], ft[i+1]], [fd[i], fd[i+1]], color=color,
                             linewidth=3)

# Y-axis dimension labels
dim_labels = ['0D — Singularity', '1D — Line', '2D — Plane', '3D — Volume', '4D — Spacetime']
for i, label in enumerate(dim_labels):
    ax_dim.text(-0.3, i, label, color='white', fontsize=7, ha='right', va='center')

ax_dim.set_ylabel('Dimensions', color='white', fontsize=12, fontweight='bold')
ax_dim.set_xlabel('Cosmic Time →', color='white', fontsize=12, fontweight='bold')
ax_dim.tick_params(colors='#666666', labelsize=8)
ax_dim.set_yticks([0, 1, 2, 3, 4])
ax_dim.set_yticklabels(['0D', '1D', '2D', '3D', '4D'], color='white', fontsize=8)
ax_dim.spines['bottom'].set_color('#333333')
ax_dim.spines['left'].set_color('#333333')
ax_dim.spines['top'].set_visible(False)
ax_dim.spines['right'].set_visible(False)

# Arrow showing dimensional collapse/expansion
ax_dim.annotate('DIMENSIONAL\nEXPANSION ↑', xy=(1.5, 3), color='#44ff44', fontsize=7,
                 ha='center', fontweight='bold')
ax_dim.annotate('DIMENSIONAL\nCOLLAPSE ↓', xy=(5.5, 1.5), color='#ff8844', fontsize=7,
                 ha='center', fontweight='bold')

# Main title
fig.suptitle('Cyclic Dimensional Cosmology: Expansion → Collapse → Rebirth',
             color='white', fontsize=16, fontweight='bold', y=0.98)

fig.text(0.5, 0.01,
         'Each cycle: dimensional explosion (Big Bang) → expansion → dimensional collapse → '
         'singularity → re-expansion  |  Matching Vedic Kalpa cycles',
         color='#888888', fontsize=9, ha='center', style='italic',
         transform=fig.transFigure)

plt.tight_layout(rect=[0.08, 0.03, 1, 0.95])
plt.savefig('output/cyclic_timeline.png', dpi=200, bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
plt.savefig('output/cyclic_timeline.pdf', bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
print("Saved: output/cyclic_timeline.png & .pdf")
plt.close()
