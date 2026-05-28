import os
import json


ROOT = os.path.join(os.path.dirname(__file__), "..")
STATS_PATH = os.path.join(ROOT, "stats.json")


def main():
    with open(STATS_PATH) as f:
        records = json.load(f)

    if not records:
        print("Pas de stats.")
        return

    gen1 = records[0]
    last = records[-1]
    best = max(records, key=lambda r: r["best_fitness"])
    biggest_brain = max(records, key=lambda r: r["best_nodes"] + r["best_connections"])

    jumps = [
        (records[i - 1], records[i], records[i]["best_fitness"] - records[i - 1]["best_fitness"])
        for i in range(1, len(records))
    ]
    biggest_jump = max(jumps, key=lambda t: t[2])
    biggest_drop = min(jumps, key=lambda t: t[2])

    print("=== MOMENTS CANDIDATS POUR LE HOOK ===\n")
    print(f"Gen 1 (chaos)   : best={gen1['best_fitness']:.0f}  médiane={gen1['median_fitness']:.0f}")
    print(f"Gen {last['gen']:>2} (final)   : best={last['best_fitness']:.0f}  médiane={last['median_fitness']:.0f}")
    print(f"Progression best: x{last['best_fitness'] / max(gen1['best_fitness'], 1):.1f}")
    print()
    print(f"Best absolu     : gen {best['gen']} -> {best['best_fitness']:.0f}")
    print(f"Plus gros saut  : gen {biggest_jump[0]['gen']} -> {biggest_jump[1]['gen']}  (+{biggest_jump[2]:.0f})")
    if biggest_drop[2] < 0:
        print(f"Régression      : gen {biggest_drop[0]['gen']} -> {biggest_drop[1]['gen']}  ({biggest_drop[2]:.0f})")
    print(f"Cerveau max     : gen {biggest_brain['gen']}  ({biggest_brain['best_nodes']} nodes, {biggest_brain['best_connections']} connexions)")
    print()
    print("=== HOOKS POSSIBLES (à adapter aux chiffres) ===")
    print(f"  - \"En {N_gens(records)} générations, l'IA est passée de {gen1['best_fitness']:.0f} à {last['best_fitness']:.0f} tuyaux.\"")
    print(f"  - \"Génération 1 : {gen1['best_fitness']:.0f} tuyaux. Génération {last['gen']} : {last['best_fitness']:.0f}.\"")
    if biggest_jump[2] > 0:
        print(f"  - \"Une seule génération a tout changé. Regardez la {biggest_jump[1]['gen']}.\"")


def N_gens(records):
    return records[-1]["gen"] - records[0]["gen"] + 1


if __name__ == "__main__":
    main()
