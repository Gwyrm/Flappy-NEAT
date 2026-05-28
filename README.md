# Flappy-NEAT

100 IA apprennent à jouer à Flappy Bird via neuro-évolution (NEAT).
Aucune n'a jamais vu le jeu. En 30 générations, une bat le record.

## Workflow vidéo

Le hook se décide **après** l'entraînement, en fonction des chiffres réels.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python src/train.py           # entraîne, sauvegarde stats + best par gen
python src/analyze.py         # sort les moments candidats pour le hook
python src/replay.py          # rejoue le best final
python src/replay.py --gen 5  # rejoue le best de la gen 5 (pour le montage)
```

`train.py` écrit :
- `best_genome.pkl` — meilleur final
- `generations/gen_XX.pkl` — meilleur de chaque génération (pour le time-lapse)
- `stats.json` — best/mean/median fitness, taille du cerveau par gen

`analyze.py` lit `stats.json` et propose les chiffres marquants : progression, plus gros saut, régression, cerveau le plus complexe.

## Stack

- `neat-python` (neuro-évolution)
- `pygame` (env Flappy custom, primitives sans assets)
- Training headless, replay rendu pour le montage
