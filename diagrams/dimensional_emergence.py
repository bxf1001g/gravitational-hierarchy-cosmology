"""
Dimensional Emergence Diagram
0D (Singularity) → 1D (Line) → 2D (Plane) → 3D (Volume) → 4D (Spacetime)

Sequential visualization of dimensional pressure-release producing new spatial degrees of freedom.
Output: diagrams/output/dimensional_emergence.png
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyArrowPatch
import os

# Create output directory
os.makedirs("output", exist_ok=True)

# Figure setup
fig, axes = plt.subplots(1, 5, figsize=(22, 5))
fig.patch.set_facecolor('#0a0a1a')

colors = {
    '0D': '#ff4444',   # Red - singularity
    '1D': '#ff8800',   # Orange - first expansion
    '2D': '#ffcc00',   # Yellow - planar
    '3D': '#44ff44',   # Green - volumetric
    '4D': '#4488ff',   # Blue - spacetime
}

titles = ['0D — Singularity', '1D — Line', '2D — Plane', '3D — Volume', '4D — Spacetime']
subtitles = [
    'Infinite density\nPure potential\nNo space, no time',
    'First expansion\nPressure finds 1 direction\nTime begins',
    'Width emerges\nUniverse becomes\na surface',
    'Depth emerges\nMatter becomes\npossible',
    'Present state\nTime unified with space\nExpansion continues'
]

for idx, ax in enumerate(axes):
    ax.set_xlim(-1.5, 1.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_aspect('equal')
    ax.set_facecolor('#0a0a1a')
    ax.axis('off')

    dim_key = list(colors.keys())[idx]
    color = colors[dim_key]

    if idx == 0:
        # 0D: Single point with glow
        for r in np.linspace(0.5, 0.02, 20):
            alpha = 0.05 + 0.4 * (1 - r / 0.5)
            circle = plt.Circle((0, 0), r, color=color, alpha=alpha)
            ax.add_patch(circle)
        ax.plot(0, 0, 'o', color='white', markersize=8, zorder=10)

    elif idx == 1:
        # 1D: Line with glow
        for w in np.linspace(0.15, 0.01, 15):
            alpha = 0.05 + 0.3 * (1 - w / 0.15)
            ax.plot([-1, 1], [0, 0], color=color, alpha=alpha, linewidth=w * 100)
        ax.plot([-1, 1], [0, 0], color='white', linewidth=2, zorder=10)
        # Direction arrows
        ax.annotate('', xy=(1.2, 0), xytext=(0.8, 0),
                     arrowprops=dict(arrowstyle='->', color=color, lw=2))
        ax.annotate('', xy=(-1.2, 0), xytext=(-0.8, 0),
                     arrowprops=dict(arrowstyle='->', color=color, lw=2))

    elif idx == 2:
        # 2D: Plane (square with glow)
        for s in np.linspace(0.1, 0, 15):
            alpha = 0.03 + 0.15 * (1 - s / 0.1)
            rect = patches.Rectangle((-1 - s, -0.8 - s), 2 + 2*s, 1.6 + 2*s,
                                      linewidth=0, facecolor=color, alpha=alpha)
            ax.add_patch(rect)
        rect = patches.Rectangle((-1, -0.8), 2, 1.6,
                                  linewidth=2, edgecolor='white', facecolor=color, alpha=0.3)
        ax.add_patch(rect)
        # Grid lines
        for x in np.linspace(-0.8, 0.8, 5):
            ax.plot([x, x], [-0.6, 0.6], color='white', alpha=0.3, linewidth=0.5)
        for y in np.linspace(-0.6, 0.6, 4):
            ax.plot([-0.8, 0.8], [y, y], color='white', alpha=0.3, linewidth=0.5)

    elif idx == 3:
        # 3D: Wireframe cube
        # Cube vertices
        s = 0.7
        front = [[-s, -s, 0], [s, -s, 0], [s, s, 0], [-s, s, 0]]
        back = [[-s*0.6, -s*0.6, 0], [s*0.6, -s*0.6, 0],
                [s*0.6, s*0.6, 0], [-s*0.6, s*0.6, 0]]
        # Offset back face
        offset = 0.4
        back_x = [b[0] + offset for b in back]
        back_y = [b[1] + offset for b in back]

        # Draw back face
        bx = back_x + [back_x[0]]
        by = back_y + [back_y[0]]
        ax.plot(bx, by, color=color, alpha=0.4, linewidth=1.5)
        ax.fill(bx, by, color=color, alpha=0.1)

        # Draw front face
        fx = [f[0] for f in front] + [front[0][0]]
        fy = [f[1] for f in front] + [front[0][1]]
        ax.plot(fx, fy, color='white', linewidth=2)
        ax.fill(fx, fy, color=color, alpha=0.2)

        # Connect front to back
        for i in range(4):
            ax.plot([front[i][0], back_x[i]], [front[i][1], back_y[i]],
                    color=color, alpha=0.5, linewidth=1.5)

    elif idx == 4:
        # 4D: Spacetime — cube with time arrow + expanding rings
        s = 0.5
        # Draw cube
        front = [[-s, -s], [s, -s], [s, s], [-s, s]]
        fx = [f[0] for f in front] + [front[0][0]]
        fy = [f[1] for f in front] + [front[0][1]]
        ax.plot(fx, fy, color='white', linewidth=1.5, alpha=0.7)

        # Expanding spacetime rings
        for r in [0.3, 0.6, 0.9, 1.2]:
            alpha = 0.5 - r * 0.3
            circle = plt.Circle((0, 0), r, fill=False, color=color,
                                alpha=max(alpha, 0.1), linewidth=1.5, linestyle='--')
            ax.add_patch(circle)

        # Time arrow
        ax.annotate('t', xy=(0, 1.3), fontsize=14, color='white',
                     ha='center', weight='bold')
        ax.annotate('', xy=(0, 1.2), xytext=(0, 0.6),
                     arrowprops=dict(arrowstyle='->', color='#ff66ff', lw=2.5))

        # Expansion arrows
        for angle in np.linspace(0, 2 * np.pi, 8, endpoint=False):
            dx = np.cos(angle)
            dy = np.sin(angle)
            ax.annotate('', xy=(dx * 1.3, dy * 1.3), xytext=(dx * 0.9, dy * 0.9),
                         arrowprops=dict(arrowstyle='->', color=color, lw=1.5, alpha=0.6))

    # Title and subtitle
    ax.set_title(titles[idx], color='white', fontsize=13, fontweight='bold', pad=12)
    ax.text(0, -1.45, subtitles[idx], color='#aaaaaa', fontsize=8,
            ha='center', va='top', style='italic')

# Arrows between panels
for i in range(4):
    # Calculate arrow position between axes
    fig.text(0.195 + i * 0.19, 0.52, '→', fontsize=28, color='#ff6600',
             ha='center', va='center', fontweight='bold',
             transform=fig.transFigure)
    fig.text(0.195 + i * 0.19, 0.44, 'PRESSURE', fontsize=6, color='#ff6600',
             ha='center', va='center', fontweight='bold', alpha=0.7,
             transform=fig.transFigure)

# Main title
fig.suptitle('Dimensional Pressure-Release: Sequential Emergence of Spatial Dimensions',
             color='white', fontsize=16, fontweight='bold', y=0.98)

fig.text(0.5, 0.02,
         'Each dimension emerges as the singularity\'s pressure finds a new direction to equalize into',
         color='#888888', fontsize=10, ha='center', style='italic',
         transform=fig.transFigure)

plt.tight_layout(rect=[0, 0.05, 1, 0.92])
plt.savefig('output/dimensional_emergence.png', dpi=200, bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
plt.savefig('output/dimensional_emergence.pdf', bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
print("Saved: output/dimensional_emergence.png & .pdf")
plt.close()
