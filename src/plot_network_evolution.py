"""Anime l'évolution des 3 poids du neurone, synchronisée au narratif vidéo.

Lit `draft/segment_durations.json` (écrit par build_draft.py) et construit
une timeline non-linéaire :
- hook : gen 50 fixe (état final qui justifie le hook « 1 seul neurone »)
- act1 : gen 1 fixe (chaos initial)
- act2 : gen 1 → gen 22 (la bascule narrée)
- act3 : gen 22 → gen 50 (la convergence)
- cta  : gen 50 fixe (état final, l'humain vs l'IA)

Sortie : network_evolution.mp4 (1080×320, 30 fps, fond opaque #1e1e28).
"""

import json
import pickle
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.animation as animation


ROOT = Path(__file__).resolve().parent.parent
GENS_DIR = ROOT / "generations"
DURATIONS_PATH = ROOT / "draft" / "segment_durations.json"
OUT_PATH = ROOT / "network_evolution.mp4"

INPUT_LABELS = {-1: "hauteur", -2: "distance", -3: "trou"}
FPS = 30
W_IN, H_IN = 10.8, 3.2
DPI = 100

SEGMENT_ORDER = ["act3", "cta"]
# Mapping (gen_start_idx, gen_end_idx) — index 0-based, sur 100 gens (0..99).
# Le banner apparaît à l'acte 3 et montre directement l'état final (gen 100).
SEGMENT_GENS = {
    "act3": (99, 99),
    "cta":  (99, 99),
}


def load_gen_weights():
    gens = []
    for pkl in sorted(GENS_DIR.glob("gen_*.pkl")):
        with open(pkl, "rb") as f:
            g = pickle.load(f)
        w = {(-1, 0): 0.0, (-2, 0): 0.0, (-3, 0): 0.0}
        for c in g.connections.values():
            if c.enabled and c.key in w:
                w[c.key] = c.weight
        gens.append(w)
    return gens


def build_timeline(durations):
    cursor = 0.0
    tl = []
    for name in SEGMENT_ORDER:
        dur = durations[name]
        gs, ge = SEGMENT_GENS[name]
        tl.append({"t_start": cursor, "t_end": cursor + dur,
                   "gen_start": gs, "gen_end": ge})
        cursor += dur
    return tl, cursor


def gen_at_time(t, timeline):
    for seg in timeline:
        if seg["t_start"] <= t <= seg["t_end"]:
            span = seg["t_end"] - seg["t_start"]
            ratio = (t - seg["t_start"]) / span if span > 0 else 0
            gen = seg["gen_start"] + ratio * (seg["gen_end"] - seg["gen_start"])
            return gen
    return timeline[-1]["gen_end"]


def render_frame(ax, weights, gen_idx, total_gens):
    ax.clear()
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.2)
    ax.axis("off")
    ax.set_facecolor("#1e1e28")

    input_pos = {-1: (2.0, 2.55), -2: (2.0, 1.6), -3: (2.0, 0.65)}
    output_pos = (8.0, 1.6)

    max_w = max((abs(w) for w in weights.values()), default=1) or 1
    for (in_id, _), w in weights.items():
        x0, y0 = input_pos[in_id]
        x1, y1 = output_pos
        color = "#7fc97f" if w > 0 else "#f0027f"
        ax.plot([x0, x1], [y0, y1], color=color,
                linewidth=1.5 + 4 * abs(w) / max_w, alpha=0.9, zorder=1)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + 0.22
        ax.text(mx, my, f"{w:+.2f}", color="white", fontsize=14, ha="center",
                bbox=dict(boxstyle="round,pad=0.25", facecolor="#1e1e28",
                          edgecolor=color, linewidth=1.6), zorder=4)

    for nid, (x, y) in input_pos.items():
        ax.add_patch(plt.Circle((x, y), 0.28, color="#577590", zorder=2))
        ax.text(x - 0.55, y, INPUT_LABELS[nid], color="white", fontsize=12,
                ha="right", va="center")

    ox, oy = output_pos
    ax.add_patch(plt.Circle((ox, oy), 0.34, color="#f9c74f", zorder=2))
    ax.text(ox + 0.55, oy, "saute ?", color="#f9c74f", fontsize=13,
            ha="left", va="center", fontweight="bold")

    ax.text(5.0, 0.12, f"génération {int(gen_idx) + 1} / {total_gens}",
            color="#bbb", fontsize=11, ha="center", style="italic")


def main():
    if not DURATIONS_PATH.exists():
        raise SystemExit(f"Manque {DURATIONS_PATH} (lance build_draft.py d'abord)")
    durations = json.loads(DURATIONS_PATH.read_text())
    gens = load_gen_weights()
    print(f"Loaded {len(gens)} generations")

    timeline, total_duration = build_timeline(durations)
    print(f"Timeline totale : {total_duration:.2f}s")
    for seg in timeline:
        print(f"  {seg['t_start']:5.2f}s → {seg['t_end']:5.2f}s : "
              f"gen {seg['gen_start']+1} → {seg['gen_end']+1}")

    n_frames = int(total_duration * FPS)

    fig = plt.figure(figsize=(W_IN, H_IN), dpi=DPI, facecolor="#1e1e28")
    ax = fig.add_axes([0, 0, 1, 1])

    def update(frame):
        t = frame / FPS
        gen_f = gen_at_time(t, timeline)
        gen_idx = max(0, min(int(round(gen_f)), len(gens) - 1))
        render_frame(ax, gens[gen_idx], gen_idx, len(gens))
        return []

    ani = animation.FuncAnimation(fig, update, frames=n_frames, blit=False)
    writer = animation.FFMpegWriter(fps=FPS, codec="libx264", bitrate=2500)
    ani.save(str(OUT_PATH), writer=writer, dpi=DPI,
             savefig_kwargs={"facecolor": "#1e1e28"})
    plt.close()
    print(f"Saved {OUT_PATH} ({n_frames} frames, {total_duration:.1f}s)")


if __name__ == "__main__":
    main()
