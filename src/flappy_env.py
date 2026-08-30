import random

WIDTH = 400
HEIGHT = 600
GRAVITY = 0.5
JUMP_VELOCITY = -8
PIPE_GAP = 100
PIPE_SPEED = 4
PIPE_SPAWN_INTERVAL = 90
BIRD_X = 80
BIRD_RADIUS = 12
PIPE_WIDTH = 60


class Bird:
    def __init__(self):
        self.y = HEIGHT / 2
        self.vy = 0
        self.alive = True
        self.score = 0      # tuyaux passés
        self.frames = 0     # frames de survie (tiebreak fitness)

    def jump(self):
        self.vy = JUMP_VELOCITY

    def step(self):
        self.vy += GRAVITY
        self.y += self.vy


class Pipe:
    def __init__(self, rng):
        self.x = WIDTH
        self.gap_y = rng.randint(100, HEIGHT - 100 - PIPE_GAP)
        self.scored = False

    def step(self):
        self.x -= PIPE_SPEED

    def offscreen(self):
        return self.x + PIPE_WIDTH < 0

    def collides(self, bird):
        if bird.y - BIRD_RADIUS < 0 or bird.y + BIRD_RADIUS > HEIGHT:
            return True
        if self.x < BIRD_X + BIRD_RADIUS and self.x + PIPE_WIDTH > BIRD_X - BIRD_RADIUS:
            if bird.y - BIRD_RADIUS < self.gap_y or bird.y + BIRD_RADIUS > self.gap_y + PIPE_GAP:
                return True
        return False


class Game:
    def __init__(self, n_birds, seed=None):
        self.rng = random.Random(seed)
        self.birds = [Bird() for _ in range(n_birds)]
        self.pipes = [Pipe(self.rng)]
        self.frame = 0

    def next_pipe_for(self, bird):
        for p in self.pipes:
            if p.x + PIPE_WIDTH > BIRD_X:
                return p
        return self.pipes[-1]

    def inputs_for(self, bird):
        p = self.next_pipe_for(bird)
        return (
            bird.y / HEIGHT,
            (p.x - BIRD_X) / WIDTH,
            (p.gap_y + PIPE_GAP / 2) / HEIGHT,
        )

    def step(self, actions):
        for bird, act in zip(self.birds, actions):
            if not bird.alive:
                continue
            if act:
                bird.jump()
            bird.step()
            bird.frames += 1

        for p in self.pipes:
            p.step()
            if not p.scored and p.x + PIPE_WIDTH < BIRD_X:
                p.scored = True
                for bird in self.birds:
                    if bird.alive:
                        bird.score += 1

        if self.frame % PIPE_SPAWN_INTERVAL == 0 and self.frame > 0:
            self.pipes.append(Pipe(self.rng))
        self.pipes = [p for p in self.pipes if not p.offscreen()]

        for bird in self.birds:
            if not bird.alive:
                continue
            for p in self.pipes:
                if p.collides(bird):
                    bird.alive = False
                    break

        self.frame += 1

    def all_dead(self):
        return all(not b.alive for b in self.birds)

    def alive_count(self):
        return sum(1 for b in self.birds if b.alive)
