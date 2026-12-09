"""Motivation slide: why it matters and the two data sources. Run: python docs/story_deck/motivation_slide.py -> figures/story/deck/mot.png"""
from pathlib import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
ROOT = Path(__file__).resolve().parents[2]; W, H = 13.333, 7.5
INK, CR, CREAM, SLATE = "#0E1825", "#990000", "#EDEBEB", "#75838F"
fig = plt.figure(figsize=(W, H), facecolor=CREAM); ax = fig.add_axes([0,0,1,1]); ax.set_xlim(0,W); ax.set_ylim(0,H); ax.axis("off")
ax.text(0.7, 6.9, "MOTIVATION", fontsize=13, color=SLATE, fontweight="bold")
ax.text(0.7, 6.15, "Can a Combine drill see pass protection?", fontsize=40, color=INK, fontweight="bold", va="center")
ax.text(0.7, 5.4, "Teams draft linemen on size and 40 speed, and neither goes with pressure allowed\nThe Combine sensor tracks how a lineman moves, ten times a second", fontsize=14, color=SLATE, va="center", linespacing=1.5)
ax.text(0.7, 3.95, "COMBINE", fontsize=13, color=CR, fontweight="bold"); ax.text(0.7, 3.2, "99", fontsize=64, color=INK, fontweight="bold", va="center"); ax.text(2.45, 3.2, "linemen scored in the wave drill\n2023 to 2025 classes", fontsize=14, color=INK, va="center", linespacing=1.4)
ax.text(7.6, 3.95, "GAME", fontsize=13, color=CR, fontweight="bold"); ax.text(7.6, 3.2, "46,364", fontsize=64, color=INK, fontweight="bold", va="center"); ax.text(10.95, 3.2, "pass-block\nsnaps scored", fontsize=15, color=INK, va="center", linespacing=1.4)
ax.add_patch(FancyArrowPatch((5.95, 3.2), (7.35, 3.2), arrowstyle="-|>", mutation_scale=34, color=CR, lw=5)); ax.text(6.65, 3.7, "Push", fontsize=20, color=CR, fontweight="bold", ha="center")
ax.plot([0.7, 12.6], [2.0, 2.0], color="#CFCFCF", lw=1)
ax.text(0.7, 1.35, "A quick read on pass protection before the draft", fontsize=22, color=INK, fontweight="bold", va="center")
ax.text(0.7, 0.55, "Combine tracking and pressure data from the NFL Big Data Bowl 2027 release", fontsize=11, color=SLATE)
fig.savefig(ROOT/"figures/story/deck/mot.png", dpi=150, facecolor=CREAM)
