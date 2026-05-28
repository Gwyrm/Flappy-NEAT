import os
import argparse
import pickle
import pygame
import neat
from flappy_env import Game, WIDTH, HEIGHT, BIRD_X, BIRD_RADIUS, PIPE_WIDTH, PIPE_GAP


ROOT = os.path.join(os.path.dirname(__file__), "..")
CONFIG_PATH = os.path.join(ROOT, "config-feedforward.txt")


def load_genome(gen):
    if gen is None:
        path = os.path.join(ROOT, "best_genome.pkl")
    else:
        path = os.path.join(ROOT, "generations", f"gen_{gen:02d}.pkl")
    with open(path, "rb") as f:
        return pickle.load(f)


def draw(screen, game, font, label):
    screen.fill((30, 30, 40))
    for p in game.pipes:
        pygame.draw.rect(screen, (80, 200, 120), (p.x, 0, PIPE_WIDTH, p.gap_y))
        pygame.draw.rect(
            screen, (80, 200, 120),
            (p.x, p.gap_y + PIPE_GAP, PIPE_WIDTH, HEIGHT - p.gap_y - PIPE_GAP),
        )
    for bird in game.birds:
        if bird.alive:
            pygame.draw.circle(screen, (240, 220, 60), (BIRD_X, int(bird.y)), BIRD_RADIUS)
    score = max(b.score for b in game.birds)
    text = font.render(f"{label} — Score: {score}", True, (255, 255, 255))
    screen.blit(text, (10, 10))


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gen", type=int, default=None, help="Génération à rejouer (sinon le best final)")
    parser.add_argument("--seed", type=int, default=None, help="Seed des pipes (42 = même séquence que training)")
    args = parser.parse_args()

    config = neat.Config(
        neat.DefaultGenome,
        neat.DefaultReproduction,
        neat.DefaultSpeciesSet,
        neat.DefaultStagnation,
        CONFIG_PATH,
    )
    genome = load_genome(args.gen)
    net = neat.nn.FeedForwardNetwork.create(genome, config)
    label = f"Gen {args.gen}" if args.gen is not None else "Best"

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(f"Flappy-NEAT — {label}")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 28)

    game = Game(1, seed=args.seed)
    running = True
    while running and not game.all_dead():
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        bird = game.birds[0]
        action = net.activate(game.inputs_for(bird))[0] > 0.5
        game.step([action])
        draw(screen, game, font, label)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    run()
