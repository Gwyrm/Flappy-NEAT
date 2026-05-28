import os
import pickle
import matplotlib.pyplot as plt


ROOT = os.path.join(os.path.dirname(__file__), "..")
BEST_PATH = os.path.join(ROOT, "best_genome.pkl")
OUT_PATH = os.path.join(ROOT, "network.png")

INPUT_LABELS = {
    -1: "bird_y\n(hauteur)",
    -2: "pipe_dist\n(distance tuyau)",
    -3: "pipe_gap_y\n(centre du trou)",
}
OUTPUT_LABEL = "jump\n(saute ?)"


def main():
    with open(BEST_PATH, "rb") as f:
        genome = pickle.load(f)

    enabled = [(c.key, c.weight) for c in genome.connections.values() if c.enabled]
    if not enabled:
        print("Aucune connexion active.")
        return

    plt.style.use("dark_background")
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")

    input_positions = {-1: (1.8, 5.5), -2: (1.8, 3.5), -3: (1.8, 1.5)}
    output_position = (8.2, 3.5)

    max_w = max(abs(w) for _, w in enabled)
    for (in_id, _), w in enabled:
        x0, y0 = input_positions[in_id]
        x1, y1 = output_position
        color = "#7fc97f" if w > 0 else "#f0027f"
        ax.plot([x0, x1], [y0, y1], color=color, linewidth=1.5 + 4 * abs(w) / max_w, alpha=0.85, zorder=1)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        ax.text(mx, my + 0.25, f"{w:+.2f}", color="white", fontsize=12, ha="center",
                bbox=dict(boxstyle="round,pad=0.3", facecolor="#1e1e28", edgecolor=color, linewidth=1.5), zorder=4)

    for nid, (x, y) in input_positions.items():
        ax.add_patch(plt.Circle((x, y), 0.6, color="#577590", zorder=2))
        ax.text(x, y, INPUT_LABELS[nid], color="white", fontsize=10, ha="center", va="center", zorder=3)

    x, y = output_position
    ax.add_patch(plt.Circle((x, y), 0.7, color="#f9c74f", zorder=2))
    ax.text(x, y, OUTPUT_LABEL, color="#1e1e28", fontsize=11, ha="center", va="center", zorder=3, fontweight="bold")

    n_nodes = len(genome.nodes)
    n_conns = len(enabled)
    plt.title(f"Le cerveau de l'IA — {n_nodes} neurone, {n_conns} connexions", fontsize=16, pad=20)
    plt.tight_layout()
    plt.savefig(OUT_PATH, dpi=140)
    print(f"Saved {OUT_PATH}")
    print(f"Nodes: {n_nodes}, Connexions: {n_conns}")
    for (in_id, _), w in enabled:
        label = INPUT_LABELS[in_id].split("\n")[0]
        print(f"  {label:>14}  -> jump   weight={w:+.3f}")


if __name__ == "__main__":
    main()
