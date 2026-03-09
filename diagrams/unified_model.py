"""
Unified Model Diagram
Both forces acting simultaneously: internal dimensional pressure + external gravitational suction.

Shows how the dual mechanism produces observed expansion.
Output: diagrams/output/unified_model.png
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import os

os.makedirs("output", exist_ok=True)

fig = plt.figure(figsize=(14, 10))
fig.patch.set_facecolor('#0a0a1a')

# ===== Main diagram: Universe with both forces =====
ax_main = fig.add_axes([0.1, 0.3, 0.55, 0.6])
ax_main.set_xlim(-4, 4)
ax_main.set_ylim(-4, 4)
ax_main.set_aspect('equal')
ax_main.set_facecolor('#0a0a1a')
ax_main.axis('off')

# External field (outermost — blue)
for r in np.linspace(3.8, 2.5, 20):
    alpha = 0.02 + 0.08 * ((r - 2.5) / 1.3)
    circle = plt.Circle((0, 0), r, fill=True, color='#001166', alpha=alpha)
    ax_main.add_patch(circle)

# Observable universe (middle — green/teal)
for r in np.linspace(2.2, 0.5, 20):
    alpha = 0.01 + 0.05 * (1 - r / 2.2)
    circle = plt.Circle((0, 0), r, fill=True, color='#004444', alpha=alpha)
    ax_main.add_patch(circle)

# Universe boundary
circle = plt.Circle((0, 0), 2.2, fill=False, color='#44dddd', linewidth=2.5, linestyle='-')
ax_main.add_patch(circle)

# Internal pressure core (innermost — red/orange glow)
for r in np.linspace(0.8, 0.1, 15):
    alpha = 0.05 + 0.2 * (1 - r / 0.8)
    circle = plt.Circle((0, 0), r, fill=True, color='#ff4400', alpha=alpha)
    ax_main.add_patch(circle)

# INTERNAL pressure arrows (red — pushing OUT from center)
n_int = 8
for i in range(n_int):
    angle = 2 * np.pi * i / n_int + 0.1
    x_start = 0.5 * np.cos(angle)
    y_start = 0.5 * np.sin(angle)
    x_end = 1.6 * np.cos(angle)
    y_end = 1.6 * np.sin(angle)
    ax_main.annotate('', xy=(x_end, y_end), xytext=(x_start, y_start),
                      arrowprops=dict(arrowstyle='->', color='#ff6644', lw=2.5, alpha=0.8))

# EXTERNAL suction arrows (blue — pulling OUT from edge)
n_ext = 8
for i in range(n_ext):
    angle = 2 * np.pi * i / n_ext + 0.3
    x_start = 2.4 * np.cos(angle)
    y_start = 2.4 * np.sin(angle)
    x_end = 3.5 * np.cos(angle)
    y_end = 3.5 * np.sin(angle)
    ax_main.annotate('', xy=(x_end, y_end), xytext=(x_start, y_start),
                      arrowprops=dict(arrowstyle='->', color='#4488ff', lw=2.5, alpha=0.8))

# Galaxies
np.random.seed(42)
for _ in range(40):
    r = np.random.uniform(0.3, 2.0)
    theta = np.random.uniform(0, 2 * np.pi)
    ax_main.plot(r * np.cos(theta), r * np.sin(theta), '*', color='white',
                  markersize=np.random.uniform(1, 4), alpha=0.4)

# Labels on the diagram
ax_main.text(0, 0, 'RESIDUAL\nPRESSURE', color='#ff8866', fontsize=8,
              ha='center', va='center', fontweight='bold')

ax_main.text(0, 2.5, 'Observable Universe Edge', color='#44dddd', fontsize=8,
              ha='center', fontweight='bold')

# External field labels at corners
for angle, label in zip([0.8, 2.3, 3.8, 5.3],
                         ['EXTERNAL\nFIELD', 'PULLING', 'FROM ALL', 'DIRECTIONS']):
    x = 3.2 * np.cos(angle)
    y = 3.2 * np.sin(angle)
    ax_main.text(x, y, label, color='#4488ff', fontsize=7,
                  ha='center', va='center', fontweight='bold', alpha=0.7)

ax_main.text(0, -3.8, 'DUAL MECHANISM: Push from within + Pull from without',
              color='white', fontsize=11, ha='center', fontweight='bold')

# ===== Legend / Explanation panel =====
ax_legend = fig.add_axes([0.68, 0.3, 0.3, 0.6])
ax_legend.set_xlim(0, 10)
ax_legend.set_ylim(0, 10)
ax_legend.set_facecolor('#0a0a1a')
ax_legend.axis('off')

# Force legend
y = 9.0
ax_legend.text(5, y, 'TWO FORCES', color='white', fontsize=13,
                ha='center', fontweight='bold')

y -= 1.0
ax_legend.annotate('', xy=(7, y), xytext=(3, y),
                    arrowprops=dict(arrowstyle='->', color='#ff6644', lw=3))
ax_legend.text(5, y - 0.5, 'Internal Dimensional\nPressure (Model A)', color='#ff6644',
                fontsize=9, ha='center', fontweight='bold')
ax_legend.text(5, y - 1.3, 'Residual energy from\nsingularity still pushing\noutward into new dimensions',
                color='#aaaaaa', fontsize=7, ha='center', style='italic')

y -= 2.8
ax_legend.annotate('', xy=(7, y), xytext=(3, y),
                    arrowprops=dict(arrowstyle='->', color='#4488ff', lw=3))
ax_legend.text(5, y - 0.5, 'External Gravitational\nSuction (Model B)', color='#4488ff',
                fontsize=9, ha='center', fontweight='bold')
ax_legend.text(5, y - 1.3, 'Near-infinite external field\npulling from all directions\n= "Dark Energy" signature',
                color='#aaaaaa', fontsize=7, ha='center', style='italic')

y -= 2.8
ax_legend.plot([1, 9], [y + 0.3, y + 0.3], color='#444444', linewidth=1)
ax_legend.text(5, y - 0.2, 'COMBINED EFFECT', color='#ffcc00', fontsize=10,
                ha='center', fontweight='bold')
ax_legend.text(5, y - 0.9, 'H(t) = f(ρ_dim + ρ_ext)', color='#ffcc00', fontsize=9,
                ha='center', fontfamily='monospace')
ax_legend.text(5, y - 1.5, 'Expansion rate determined\nby BOTH mechanisms\n\nEarly universe: pressure dominates\nLate universe: suction dominates\nTransition: z ≈ 0.7',
                color='#aaaaaa', fontsize=7, ha='center', style='italic')

# ===== Timeline at bottom =====
ax_time = fig.add_axes([0.1, 0.05, 0.85, 0.2])
ax_time.set_xlim(0, 10)
ax_time.set_ylim(0, 3)
ax_time.set_facecolor('#0a0a1a')
ax_time.axis('off')

# Timeline arrow
ax_time.annotate('', xy=(9.5, 1.5), xytext=(0.5, 1.5),
                  arrowprops=dict(arrowstyle='->', color='white', lw=2))

# Time labels
events = [
    (1.0, 'Big Bang', '#ff4444', 'Dimensional\nexplosion'),
    (3.0, 'Radiation Era', '#ff8800', 'Pressure\ndominates'),
    (5.0, 'Matter Era', '#ffcc00', 'Both forces\ncomparable'),
    (6.5, 'z ≈ 0.7', '#44ff44', 'Acceleration\nbegins'),
    (8.0, 'Now', '#4488ff', 'Suction\ndominates'),
    (9.5, 'Future', '#8844ff', 'Full external\ndomination?')
]

for x, label, color, desc in events:
    ax_time.plot(x, 1.5, 'o', color=color, markersize=10, zorder=10)
    ax_time.text(x, 2.2, label, color=color, fontsize=8, ha='center', fontweight='bold')
    ax_time.text(x, 0.6, desc, color='#aaaaaa', fontsize=6.5, ha='center', style='italic')

# Gradient bar showing transition
for i in range(100):
    x = 1.0 + (i / 100) * 7.0
    r = max(0, 1.0 - i / 100)
    b = min(1, i / 100)
    ax_time.plot([x, x], [1.35, 1.65], color=(r, 0.3, b), linewidth=2, alpha=0.3)

ax_time.text(2.0, 0.1, '← Pressure dominated', color='#ff6644', fontsize=8, fontweight='bold')
ax_time.text(8.0, 0.1, 'Suction dominated →', color='#4488ff', fontsize=8,
              ha='right', fontweight='bold')
ax_time.text(5, 2.8, 'COSMIC TIMELINE: Transition Between Dual Mechanisms',
              color='white', fontsize=10, ha='center', fontweight='bold')

# Main title
fig.suptitle('Unified Dual-Mechanism Framework for Cosmic Expansion',
             color='white', fontsize=16, fontweight='bold', y=0.97)

plt.savefig('output/unified_model.png', dpi=200, bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
plt.savefig('output/unified_model.pdf', bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
print("Saved: output/unified_model.png & .pdf")
plt.close()
