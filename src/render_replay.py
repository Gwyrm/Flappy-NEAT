import os
import argparse
import pickle
import pygame
import neat
import imageio.v2 as imageio
from flappy_env import Game, WIDTH, HEIGHT, BIRD_X, BIRD_RADIUS, PIPE_WIDTH, PIPE_GAP


ROOT = os.path.join(os.path.dirname(__file__), "..")
CONFIG_PATH = os.path.join(ROOT, "config-feedforward.txt")
REPLAYS_DIR = os.path.join(ROOT, "replays")
SCALE = 2
MAX_FRAMES = 8000


def load_genome(gen):
    if gen is None:
        path = os.path.join(ROOT, "best_genome.pkl")
    else:
        path = os.path.join(ROOT, "generations", f"gen_{gen:02d}.pkl")
    with open(path, "rb") as f:
        return pickle.load(f)


def draw(surface, game, font, label):
    surface.fill((30, 30, 40))
    for p in game.pipes:
        pygame.draw.rect(surface, (80, 200, 120),
                         (p.x * SCALE, 0, PIPE_WIDTH * SCALE, p.gap_y * SCALE))
        pygame.draw.rect(
            surface, (80, 200, 120),
            (p.x * SCALE, (p.gap_y + PIPE_GAP) * SCALE,
             PIPE_WIDTH * SCALE, (HEIGHT - p.gap_y - PIPE_GAP) * SCALE),
        )
    for bird in game.birds:
        if bird.alive:
            pygame.draw.circle(surface, (240, 220, 60),
                               (BIRD_X * SCALE, int(bird.y * SCALE)),
                               BIRD_RADIUS * SCALE)
    score = max(b.score for b in game.birds)
    text = font.render(f"{label} — Tuyaux : {score}", True, (255, 255, 255))
    surface.blit(text, (20, 20))


def render(gen, seed):
    config = neat.Config(
        neat.DefaultGenome,
        neat.DefaultReproduction,
        neat.DefaultSpeciesSet,
        neat.DefaultStagnation,
        CONFIG_PATH,
    )
    genome = load_genome(gen)
    net = neat.nn.FeedForwardNetwork.create(genome, config)
    label = f"Gen {gen}" if gen is not None else "Best"

    pygame.init()
    surface = pygame.Surface((WIDTH * SCALE, HEIGHT * SCALE))
    font = pygame.font.SysFont(None, 36)

    os.makedirs(REPLAYS_DIR, exist_ok=True)
    suffix = f"gen_{gen:02d}" if gen is not None else "best"
    if seed is not None:
        suffix += f"_seed{seed}"
    out_path = os.path.join(REPLAYS_DIR, f"{suffix}.mp4")

    game = Game(1, seed=seed)
    writer = imageio.get_writer(out_path, fps=60, codec="libx264", quality=8, macro_block_size=1)

    for _ in range(MAX_FRAMES):
        if game.all_dead():
            break
        bird = game.birds[0]
        action = net.activate(game.inputs_for(bird))[0] > 0.5
        game.step([action])
        draw(surface, game, font, label)
        frame = pygame.surfarray.array3d(surface).swapaxes(0, 1)
        writer.append_data(frame)

    writer.close()
    pygame.quit()
    print(f"Rendu {out_path}  (score: {game.birds[0].score})")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gen", type=int, default=None)
    parser.add_argument("--seed", type=int, default=42, help="42 = même séquence que training")
    args = parser.parse_args()
    render(args.gen, args.seed)


if __name__ == "__main__":
    main()
