import os
import json
import pickle
import statistics
import neat
from flappy_env import Game


ROOT = os.path.join(os.path.dirname(__file__), "..")
CONFIG_PATH = os.path.join(ROOT, "config-feedforward.txt")
GENERATIONS_DIR = os.path.join(ROOT, "generations")
BEST_PATH = os.path.join(ROOT, "best_genome.pkl")
STATS_PATH = os.path.join(ROOT, "stats.json")
MAX_FRAMES = 10000
N_GENERATIONS = 100
TRAIN_SEED = 42


class Tracker(neat.reporting.BaseReporter):
    def __init__(self):
        self.gen = 0
        self.records = []
        os.makedirs(GENERATIONS_DIR, exist_ok=True)

    def start_generation(self, generation):
        self.gen = generation

    def post_evaluate(self, config, population, species, best_genome):
        fitnesses = [g.fitness for g in population.values() if g.fitness is not None]
        record = {
            "gen": self.gen,
            "best_fitness": best_genome.fitness,
            "mean_fitness": statistics.mean(fitnesses),
            "median_fitness": statistics.median(fitnesses),
            "n_species": len(species.species),
            "best_nodes": len(best_genome.nodes),
            "best_connections": sum(1 for c in best_genome.connections.values() if c.enabled),
        }
        self.records.append(record)
        with open(os.path.join(GENERATIONS_DIR, f"gen_{self.gen:02d}.pkl"), "wb") as f:
            pickle.dump(best_genome, f)


def eval_genomes(genomes, config):
    nets = []
    genome_list = []
    for _, genome in genomes:
        genome.fitness = 0
        nets.append(neat.nn.FeedForwardNetwork.create(genome, config))
        genome_list.append(genome)

    game = Game(len(genomes), seed=TRAIN_SEED)

    for _ in range(MAX_FRAMES):
        actions = []
        for i, bird in enumerate(game.birds):
            if not bird.alive:
                actions.append(False)
                continue
            output = nets[i].activate(game.inputs_for(bird))
            actions.append(output[0] > 0.5)
        game.step(actions)
        if game.all_dead():
            break

    for i, bird in enumerate(game.birds):
        genome_list[i].fitness = bird.score + bird.frames / 600.0


def run():
    config = neat.Config(
        neat.DefaultGenome,
        neat.DefaultReproduction,
        neat.DefaultSpeciesSet,
        neat.DefaultStagnation,
        CONFIG_PATH,
    )
    pop = neat.Population(config)
    pop.add_reporter(neat.StdOutReporter(True))
    tracker = Tracker()
    pop.add_reporter(tracker)

    winner = pop.run(eval_genomes, N_GENERATIONS)

    with open(BEST_PATH, "wb") as f:
        pickle.dump(winner, f)
    with open(STATS_PATH, "w") as f:
        json.dump(tracker.records, f, indent=2)
    print(f"Saved best genome to {BEST_PATH}")
    print(f"Saved stats to {STATS_PATH}")
    print(f"Saved per-gen genomes to {GENERATIONS_DIR}/")


if __name__ == "__main__":
    run()
