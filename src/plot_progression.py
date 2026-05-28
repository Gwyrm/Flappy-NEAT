import os
import json
import matplotlib.pyplot as plt


ROOT = os.path.join(os.path.dirname(__file__), "..")
STATS_PATH = os.path.join(ROOT, "stats.json")
OUT_PATH = os.path.join(ROOT, "progression.png")


def main():
    with open(STATS_PATH) as f:
        records = json.load(f)

    gens = [r["gen"] for r in records]
    best = [r["best_fitness"] for r in records]
    mean = [r["mean_fitness"] for r in records]
    median = [r["median_fitness"] for r in records]

    pivot = max(
        ((records[i], records[i - 1]["best_fitness"], records[i]["best_fitness"] - records[i - 1]["best_fitness"])
         for i in range(1, len(records))),
        key=lambda t: t[2],
    )

    plt.style.use("dark_background")
    plt.figure(figsize=(10, 6))
    plt.plot(gens, best, label="Best", linewidth=2.5, color="#f9c74f")
    plt.plot(gens, mean, label="Moyenne", linewidth=1.5, color="#90be6d", alpha=0.85)
    plt.plot(gens, median, label="Médiane", linewidth=1.5, color="#577590", alpha=0.85)

    plt.axvline(pivot[0]["gen"], color="#f94144", linestyle="--", alpha=0.6)
    plt.annotate(
        f"Pivot gen {pivot[0]['gen']}\n+{pivot[2]:.0f} tuyaux",
        xy=(pivot[0]["gen"], pivot[0]["best_fitness"]),
        xytext=(pivot[0]["gen"] + 2, pivot[0]["best_fitness"] - 80),
        color="#f94144", fontsize=11, fontweight="bold",
    )

    plt.title("Flappy-NEAT — progression par génération", fontsize=14)
    plt.xlabel("Génération")
    plt.ylabel("Tuyaux passés (fitness)")
    plt.legend(loc="upper left")
    plt.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig(OUT_PATH, dpi=140)
    print(f"Saved {OUT_PATH}")


if __name__ == "__main__":
    main()
