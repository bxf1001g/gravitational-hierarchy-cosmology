"""
Hydraulic Pressure Metaphor Diagram
Iron ball under infinite pressure → confinement breaks → explosive directional expansion

Illustrates how the Big Bang mechanism mirrors hydraulic pressure release.
Output: diagrams/output/hydraulic_pressure_metaphor.png
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import os

os.makedirs("output", exist_ok=True)

fig, axes = plt.subplots(1, 4, figsize=(20, 5.5))
fig.patch.set_facecolor('#0a0a1a')

stages = [
    'I. CONFINEMENT',
    'II. RUPTURE',
    'III. EXPANSION',
    'IV. EQUALIZATION'
]

stage_desc = [
    'Maximum pressure\nAbsolute confinement\nNo outlet exists',
    'Confinement fails\nPressure finds first crack\nExplosive directional release',
    'Expansion into every\navailable direction\nPressure drives outward',
    'Pressure gradually equalizes\nExpansion slows (but continues)\nResidual pressure = Dark Energy'
]

physics_label = [
    'SINGULARITY\n(0D — No space, no time)',
    'BIG BANG\n(0D → 1D phase transition)',
    'INFLATION + EXPANSION\n(1D → 2D → 3D → 4D)',
    'PRESENT UNIVERSE\n(Still expanding — pressure\nnot yet equalized)'
]

for idx, ax in enumerate(axes):
    ax.set_xlim(-2, 2)
    ax.set_ylim(-2, 2)
    ax.set_aspect('equal')
    ax.set_facecolor('#0a0a1a')
    ax.axis('off')

    if idx == 0:
        # Stage 1: Confined sphere with inward pressure arrows
        # Outer pressure field (red glow)
        for r in np.linspace(1.8, 0.6, 25):
            alpha = 0.03 + 0.1 * ((r - 0.6) / 1.2)
            circle = plt.Circle((0, 0), r, fill=True, color='#ff2200', alpha=alpha)
            ax.add_patch(circle)

        # Core sphere
        core = plt.Circle((0, 0), 0.5, fill=True, color='#ffffff', alpha=0.9)
        ax.add_patch(core)
        core_glow = plt.Circle((0, 0), 0.55, fill=False, color='#ffcc00', linewidth=2, alpha=0.8)
        ax.add_patch(core_glow)

        # Inward pressure arrows
        n_arrows = 12
        for i in range(n_arrows):
            angle = 2 * np.pi * i / n_arrows
            x_start = 1.6 * np.cos(angle)
            y_start = 1.6 * np.sin(angle)
            x_end = 0.7 * np.cos(angle)
            y_end = 0.7 * np.sin(angle)
            ax.annotate('', xy=(x_end, y_end), xytext=(x_start, y_start),
                         arrowprops=dict(arrowstyle='->', color='#ff4444', lw=2, alpha=0.8))

        ax.text(0, 0, '∞', color='#0a0a1a', fontsize=20, ha='center', va='center', fontweight='bold')

    elif idx == 1:
        # Stage 2: Rupture — cracks appearing, one strong directional release
        # Sphere with cracks
        core = plt.Circle((0, 0), 0.6, fill=True, color='#ffaa00', alpha=0.7)
        ax.add_patch(core)

        # Crack lines
        crack_angles = [0.3, 1.1, 2.5, 3.8, 5.2]
        for ca in crack_angles:
            x1 = 0.3 * np.cos(ca)
            y1 = 0.3 * np.sin(ca)
            x2 = 0.7 * np.cos(ca)
            y2 = 0.7 * np.sin(ca)
            ax.plot([x1, x2], [y1, y2], color='white', linewidth=3, alpha=0.9)

        # Explosive release in primary direction
        for w in np.linspace(0.3, 0.02, 10):
            alpha = 0.1 + 0.3 * (1 - w / 0.3)
            ax.plot([0.6, 1.8], [0, 0], color='#ffff00', alpha=alpha, linewidth=w * 80)

        ax.annotate('', xy=(1.8, 0), xytext=(0.6, 0),
                     arrowprops=dict(arrowstyle='->', color='#ffff00', lw=3))

        # Remaining inward pressure (weaker)
        for i in range(8):
            angle = 2 * np.pi * i / 8
            if abs(angle) > 0.3 and abs(angle) < 5.9:  # Skip the rupture direction
                x_start = 1.5 * np.cos(angle)
                y_start = 1.5 * np.sin(angle)
                x_end = 0.8 * np.cos(angle)
                y_end = 0.8 * np.sin(angle)
                ax.annotate('', xy=(x_end, y_end), xytext=(x_start, y_start),
                             arrowprops=dict(arrowstyle='->', color='#ff4444', lw=1.5, alpha=0.4))

        # Shock wave
        arc = patches.Arc((0.6, 0), 1.0, 1.5, angle=0, theta1=-60, theta2=60,
                           color='#ffff00', linewidth=2, alpha=0.5)
        ax.add_patch(arc)

    elif idx == 2:
        # Stage 3: Full expansion in all directions
        # Central remnant
        core = plt.Circle((0, 0), 0.3, fill=True, color='#44ff44', alpha=0.5)
        ax.add_patch(core)

        # Expansion arrows in all directions
        n_arrows = 16
        for i in range(n_arrows):
            angle = 2 * np.pi * i / n_arrows
            x_start = 0.4 * np.cos(angle)
            y_start = 0.4 * np.sin(angle)
            x_end = 1.5 * np.cos(angle)
            y_end = 1.5 * np.sin(angle)

            # Arrow with decreasing opacity showing expansion
            ax.annotate('', xy=(x_end, y_end), xytext=(x_start, y_start),
                         arrowprops=dict(arrowstyle='->', color='#44ff44', lw=2, alpha=0.7))

        # Expansion wave fronts
        for r in [0.6, 1.0, 1.4]:
            circle = plt.Circle((0, 0), r, fill=False, color='#44ff44',
                                alpha=0.3, linewidth=1.5, linestyle='--')
            ax.add_patch(circle)

        # Small dots representing matter forming
        np.random.seed(42)
        for _ in range(30):
            r = np.random.uniform(0.4, 1.3)
            theta = np.random.uniform(0, 2 * np.pi)
            x = r * np.cos(theta)
            y = r * np.sin(theta)
            ax.plot(x, y, '.', color='white', markersize=2, alpha=0.5)

    elif idx == 3:
        # Stage 4: Present universe — still expanding but slower
        # Large diffuse structure
        for r in np.linspace(1.7, 0.2, 20):
            alpha = 0.02 + 0.08 * (1 - r / 1.7)
            circle = plt.Circle((0, 0), r, fill=True, color='#4488ff', alpha=alpha)
            ax.add_patch(circle)

        # Galaxies / structure
        np.random.seed(123)
        for _ in range(50):
            r = np.random.uniform(0.2, 1.4)
            theta = np.random.uniform(0, 2 * np.pi)
            x = r * np.cos(theta)
            y = r * np.sin(theta)
            size = np.random.uniform(1, 4)
            ax.plot(x, y, '*', color='white', markersize=size, alpha=0.6)

        # Gentle expansion arrows (residual pressure)
        n_arrows = 8
        for i in range(n_arrows):
            angle = 2 * np.pi * i / n_arrows
            x_start = 1.3 * np.cos(angle)
            y_start = 1.3 * np.sin(angle)
            x_end = 1.7 * np.cos(angle)
            y_end = 1.7 * np.sin(angle)
            ax.annotate('', xy=(x_end, y_end), xytext=(x_start, y_start),
                         arrowprops=dict(arrowstyle='->', color='#4488ff', lw=1.5, alpha=0.5))

        # Label residual pressure
        ax.text(0, 0, 'Dark\nEnergy', color='#4488ff', fontsize=9,
                ha='center', va='center', fontweight='bold', alpha=0.8)

    # Labels
    ax.text(0, 1.9, stages[idx], color='white', fontsize=11, ha='center',
            va='center', fontweight='bold')
    ax.text(0, -1.65, stage_desc[idx], color='#aaaaaa', fontsize=7,
            ha='center', va='top', style='italic')
    ax.text(0, -1.95, physics_label[idx], color='#ffcc00', fontsize=6.5,
            ha='center', va='top', fontweight='bold')

# Arrows between panels
for i in range(3):
    fig.text(0.26 + i * 0.235, 0.55, '⟶', fontsize=24, color='#ff8800',
             ha='center', va='center', fontweight='bold',
             transform=fig.transFigure)

# Main title
fig.suptitle('The Hydraulic Pressure Model of the Big Bang',
             color='white', fontsize=16, fontweight='bold', y=0.99)

fig.text(0.5, 0.01,
         'Like hydraulic pressure on a confined sphere — when confinement breaks, '
         'expansion is explosive and finds every available direction',
         color='#888888', fontsize=9, ha='center', style='italic',
         transform=fig.transFigure)

plt.tight_layout(rect=[0, 0.06, 1, 0.93])
plt.savefig('output/hydraulic_pressure_metaphor.png', dpi=200, bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
plt.savefig('output/hydraulic_pressure_metaphor.pdf', bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
print("Saved: output/hydraulic_pressure_metaphor.png & .pdf")
plt.close()
