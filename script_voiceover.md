# Script voix off — Flappy-NEAT

Cible : TikTok / Reels / Shorts 9:16, ~90 s, faceless.
TTS : Coqui XTTS-v2 (voix FR).

## Timeline + visuels

| Time     | Visuel principal                                     | Surimpression                |
|----------|------------------------------------------------------|------------------------------|
| 0-5 s    | Split : `gen_01_seed42.mp4` ‖ `gen_49_seed42.mp4`     | Texte « 3 connexions »       |
| 5-20 s   | `gen_01_seed42.mp4` plein écran                       | Compteur « 100 → 1 vivant »  |
| 20-45 s  | `progression.png` (anim. ligne) + flash `gen_22`      | Marqueur rouge gen 22        |
| 45-75 s  | `network.png` + zoom sur chaque poids                 | Annotations +2,72 / −3,09    |
| 75-90 s  | `gen_49_seed42.mp4` slow-mo + score qui pulse         | CTA + nom du repo            |

---

## FR (~180 mots, ~90 s à 130 wpm)

### Hook (0-5 s)

> Trois connexions. C'est tout ce qu'il a fallu à cette IA pour battre Flappy Bird 548 fois d'affilée.

### Acte 1 — Setup (5-20 s)

> Au départ, 100 IA. Aucune n'a jamais vu le jeu. Personne ne leur a expliqué les règles.
>
> Génération 1 : elles tombent presque toutes immédiatement. Le meilleur oiseau tient… 92 tuyaux.

### Acte 2 — Pivot (20-45 s)

> À chaque génération, les pires meurent. Les meilleures se reproduisent avec des mutations. Pas de stratégie codée. Juste de la sélection naturelle.
>
> Et puis, génération 22, quelque chose bascule. Plus 257 tuyaux d'un coup. La courbe explose.
>
> Mais le plus dingue, ce n'est pas la performance.

### Acte 3 — Pay-off (45-75 s)

> C'est ça. Voilà le cerveau de l'IA. Un seul neurone. Trois connexions. C'est tout.
>
> Plus 2,72 si l'oiseau est trop bas. Moins 3,09 si le trou est plus haut. La distance au tuyau ? Ignorée.
>
> Exactement comme un humain joue.

### CTA (75-90 s)

> Pas besoin d'un cerveau immense. Trois poids bien réglés suffisent.
>
> Génération 49 : 548 tuyaux d'affilée.
>
> Quel jeu je dresse la semaine prochaine ? Dis-le en commentaire.

---

## Notes XTTS-v2

- Pauses respiratoires : `…` plutôt que `...` (XTTS marque mieux).
- Nombres : laisser en chiffres (`548`, `2,72`) — XTTS lit correctement. Si la diction de `2,72` dérape, écrire `deux virgule soixante-douze`.
- Tempo cible 130-140 wpm. Si la voix accélère, splitter les phrases plus longues.
- Captions burnées au montage (TikTok favorise les vidéos sous-titrées) — caler les sous-titres sur les blocs ci-dessus, **pas** mot-à-mot.

## Variante de hook (backup A/B testing)

Si la version « 3 connexions… » sous-performe sur les 1 000 premières vues, swap pour :

> Cette IA bat Flappy Bird avec **un seul neurone**. Pas mille. Un.
