"""
External Gravitational Suction Model Diagram
Our observable universe pulled outward from ALL directions by a surrounding near-infinite field.

Shows Model B: Dark energy as the signature of external gravitational attraction.
Output: diagrams/output/external_suction_model.png
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import os

os.makedirs("output", exist_ok=True)

fig, axes = plt.subplots(1, 3, figsize=(20, 7))
fig.patch.set_facecolor('#0a0a1a')

# ===== Panel 1: Standard Dark Energy Model =====
ax = axes[0]
ax.set_xlim(-3, 3)
ax.set_ylim(-3, 3)
ax.set_aspect('equal')
ax.set_facecolor('#0a0a1a')
ax.axis('off')

# Universe bubble
for r in np.linspace(2.0, 0.5, 20):
    alpha = 0.02 + 0.06 * (1 - r / 2.0)
    circle = plt.Circle((0, 0), r, fill=True, color='#884488', alpha=alpha)
    ax.add_patch(circle)

# Edge of observable universe
circle = plt.Circle((0, 0), 2.0, fill=False, color='#aa66aa', linewidth=2, linestyle='--')
ax.add_patch(circle)

# Internal expansion arrows (pushing OUT from inside)
n = 12
for i in range(n):
    angle = 2 * np.pi * i / n
    ax.annotate('', xy=(1.8 * np.cos(angle), 1.8 * np.sin(angle)),
                xytext=(0.8 * np.cos(angle), 0.8 * np.sin(angle)),
                arrowprops=dict(arrowstyle='->', color='#ff4444', lw=2.5, alpha=0.8))

# Central label
ax.text(0, 0, 'DARK\nENERGY\n(internal)', color='#ff4444', fontsize=10,
        ha='center', va='center', fontweight='bold')

# Galaxies
np.random.seed(42)
for _ in range(25):
    r = np.random.uniform(0.3, 1.7)
    theta = np.random.uniform(0, 2 * np.pi)
    ax.plot(r * np.cos(theta), r * np.sin(theta), '*', color='white',
            markersize=np.random.uniform(2, 5), alpha=0.5)

ax.text(0, 2.7, 'STANDARD MODEL', color='#ff4444', fontsize=12,
        ha='center', fontweight='bold')
ax.text(0, -2.5, 'Space expands from WITHIN\nDark energy = internal repulsive force\n"Pushing the door from inside"',
        color='#aaaaaa', fontsize=8, ha='center', style='italic')

# ===== Panel 2: External Suction Model (YOUR THEORY) =====
ax = axes[1]
ax.set_xlim(-3, 3)
ax.set_ylim(-3, 3)
ax.set_aspect('equal')
ax.set_facecolor('#0a0a1a')
ax.axis('off')

# External field (surrounding dark blue glow)
for r in np.linspace(2.8, 2.0, 15):
    alpha = 0.05 + 0.15 * ((r - 2.0) / 0.8)
    circle = plt.Circle((0, 0), r, fill=True, color='#0044aa', alpha=alpha)
    ax.add_patch(circle)

# Observable universe bubble (smaller, being pulled)
for r in np.linspace(1.5, 0.3, 15):
    alpha = 0.02 + 0.08 * (1 - r / 1.5)
    circle = plt.Circle((0, 0), r, fill=True, color='#226622', alpha=alpha)
    ax.add_patch(circle)

# Edge of observable universe
circle = plt.Circle((0, 0), 1.5, fill=False, color='#44ff44', linewidth=2)
ax.add_patch(circle)

# External PULL arrows (from outside pulling outward)
n = 12
for i in range(n):
    angle = 2 * np.pi * i / n
    ax.annotate('', xy=(2.6 * np.cos(angle), 2.6 * np.sin(angle)),
                xytext=(1.7 * np.cos(angle), 1.7 * np.sin(angle)),
                arrowprops=dict(arrowstyle='->', color='#4488ff', lw=2.5, alpha=0.9))

# External field label
for angle in [0.5, 1.8, 3.5, 5.0]:
    x = 2.3 * np.cos(angle)
    y = 2.3 * np.sin(angle)

# Central label
ax.text(0, 0, 'OBSERVABLE\nUNIVERSE', color='#44ff44', fontsize=9,
        ha='center', va='center', fontweight='bold')

# External field label
ax.text(2.1, 2.2, 'EXTERNAL', color='#4488ff', fontsize=8,
        ha='center', fontweight='bold', alpha=0.8)
ax.text(-2.1, -2.2, 'GRAVITATIONAL', color='#4488ff', fontsize=8,
        ha='center', fontweight='bold', alpha=0.8)
ax.text(2.1, -2.2, 'FIELD', color='#4488ff', fontsize=8,
        ha='center', fontweight='bold', alpha=0.8)
ax.text(-2.1, 2.2, 'SURROUNDING', color='#4488ff', fontsize=8,
        ha='center', fontweight='bold', alpha=0.8)

# Galaxies
np.random.seed(42)
for _ in range(25):
    r = np.random.uniform(0.2, 1.3)
    theta = np.random.uniform(0, 2 * np.pi)
    ax.plot(r * np.cos(theta), r * np.sin(theta), '*', color='white',
            markersize=np.random.uniform(2, 5), alpha=0.5)

ax.text(0, 2.85, 'MODEL B — EXTERNAL SUCTION', color='#4488ff', fontsize=12,
        ha='center', fontweight='bold')
ax.text(0, -2.75, 'Universe pulled OUTWARD from all sides\nDark energy = external gravitational signature\n"Pulling the door from outside"',
        color='#aaaaaa', fontsize=8, ha='center', style='italic')

# ===== Panel 3: Comparison / Key Insight =====
ax = axes[2]
ax.set_xlim(-3, 3)
ax.set_ylim(-3, 3)
ax.set_aspect('equal')
ax.set_facecolor('#0a0a1a')
ax.axis('off')

# The universe with BOTH forces
# External field
for r in np.linspace(2.8, 2.0, 10):
    alpha = 0.03 + 0.1 * ((r - 2.0) / 0.8)
    circle = plt.Circle((0, 0), r, fill=True, color='#0044aa', alpha=alpha)
    ax.add_patch(circle)

# Universe
for r in np.linspace(1.5, 0.3, 15):
    alpha = 0.02 + 0.06 * (1 - r / 1.5)
    circle = plt.Circle((0, 0), r, fill=True, color='#448844', alpha=alpha)
    ax.add_patch(circle)

circle = plt.Circle((0, 0), 1.5, fill=False, color='#44ff44', linewidth=2)
ax.add_patch(circle)

# Why isotropic? Text explanation
text_block = (
    "WHY EXPANSION LOOKS UNIFORM:\n\n"
    "If external field surrounds us\n"
    "from ALL directions equally →\n\n"
    "Pull from every side simultaneously\n"
    "= isotropic stretching\n"
    "= indistinguishable from\n"
    "  internal dark energy\n\n"
    "Like being pulled equally\n"
    "from all sides — you don't move\n"
    "anywhere, but you get\n"
    "STRETCHED in all directions"
)
ax.text(0, 0, text_block, color='white', fontsize=8,
        ha='center', va='center', fontfamily='monospace',
        bbox=dict(boxstyle='round,pad=0.5', facecolor='#1a1a3a', edgecolor='#4488ff',
                  alpha=0.9, linewidth=2))

ax.text(0, 2.85, 'KEY INSIGHT', color='#ffcc00', fontsize=12,
        ha='center', fontweight='bold')

# Main title
fig.suptitle('External Gravitational Suction: A New Model for Dark Energy',
             color='white', fontsize=16, fontweight='bold', y=0.99)

fig.text(0.5, 0.01,
         '"Dark energy is not a property of our universe — '
         'it is the signature of the field pulling it." — B. Chandar',
         color='#ffcc00', fontsize=10, ha='center', style='italic',
         transform=fig.transFigure)

plt.tight_layout(rect=[0, 0.04, 1, 0.94])
plt.savefig('output/external_suction_model.png', dpi=200, bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
plt.savefig('output/external_suction_model.pdf', bbox_inches='tight',
            facecolor='#0a0a1a', edgecolor='none')
print("Saved: output/external_suction_model.png & .pdf")
plt.close()
