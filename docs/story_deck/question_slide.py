"""Opening slide: the core question alone. Run: python docs/story_deck/question_slide.py -> figures/story/deck/q.png"""
from pathlib import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
ROOT = Path(__file__).resolve().parents[2]; W, H = 13.333, 7.5
INK, CR, MUTE, SLATE = "#0E1825", "#990000", "#A0ABB4", "#75838F"
fig = plt.figure(figsize=(W, H), facecolor=INK); ax = fig.add_axes([0,0,1,1]); ax.set_xlim(0,W); ax.set_ylim(0,H); ax.axis("off")
ax.add_patch(Rectangle((0.9, 2.25), 0.12, 3.2, fc=CR, ec="none"))
ax.text(0.9, 6.5, "THE QUESTION", fontsize=14, color=MUTE, fontweight="bold")
ax.text(1.4, 3.85, "Does a lineman's burst in the\nCombine wave drill show up\nas less pressure allowed\nin the NFL?", fontsize=44, color="white", fontweight="bold", va="center", linespacing=1.3)
ax.text(0.9, 0.7, "Logan Johnson, IU Indianapolis  |  NFL Big Data Bowl 2027", fontsize=11, color=SLATE)
fig.savefig(ROOT/"figures/story/deck/q.png", dpi=150, facecolor=INK)
