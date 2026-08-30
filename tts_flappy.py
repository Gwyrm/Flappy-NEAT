"""TTS XTTS-v2 (voix Damien Black, FR) pour les 5 segments de Flappy-NEAT.

Génération phrase par phrase pour stabilité XTTS (phrases longues → artefacts).
Concat avec silence entre les phrases, et padding silence aux extrémités.

Lancer :
    cd /Users/pierre/Projets/videos/Flappy-NEAT
    COQUI_TOS_AGREED=1 /Users/pierre/Projets/videos/AI-Dream/.venv/bin/python tts_flappy.py
"""

import re
import wave
from pathlib import Path

import torch
import transformers.pytorch_utils as _pu
if not hasattr(_pu, "isin_mps_friendly"):
    _pu.isin_mps_friendly = torch.isin

from TTS.api import TTS


VOICE = "Damien Black"
LANG = "fr"
OUT_DIR = Path(__file__).resolve().parent / "draft"
TMP_DIR = OUT_DIR / "_tmp"
OUT_DIR.mkdir(exist_ok=True)

PAD_SECONDS = 0.18
INTER_SENTENCE_SILENCE = 0.18


SEGMENTS = [
    ("hook", "Cette IA joue à Flappy Bird avec un seul neurone. Pas un million, juste un seul."),
    ("act1", "On crée cent oiseaux artificiels, qui jouent en parallèle. Les premières générations s'écrasent presque immédiatement, à peine quelques tuyaux franchis."),
    ("act2", "On garde les meilleurs, et cent nouveaux oiseaux naissent, un peu modifiés. La progression se fait par paliers : à la vingt-troisième génération, à la trente-huitième, et le plus gros saut à la cinquante-huitième."),
    ("act3", "Voilà son cerveau au complet. On lui a donné trois informations : la hauteur du trou, sa position, et la distance au tuyau. Mais elle utilise surtout les deux premières. La distance, elle s'en sert dix fois moins."),
    ("cta", "Un humain entraîné peut faire mieux, c'est vrai. Mais lui a quatre-vingt-six milliards de neurones. Elle, elle se contente de trois règles."),
]


def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def write_silence(writer, params, seconds):
    n_bytes = int(seconds * params.framerate) * params.nchannels * params.sampwidth
    writer.writeframes(b"\x00" * n_bytes)


def concat_wavs_with_silence(sources, dest, inter_silence, pad):
    with wave.open(str(sources[0]), "rb") as r0:
        params = r0.getparams()
    with wave.open(str(dest), "wb") as w:
        w.setparams(params)
        write_silence(w, params, pad)
        for i, src in enumerate(sources):
            with wave.open(str(src), "rb") as r:
                w.writeframes(r.readframes(r.getnframes()))
            if i < len(sources) - 1:
                write_silence(w, params, inter_silence)
        write_silence(w, params, pad)


def generate_segment(name, text, tts):
    sentences = split_sentences(text)
    print(f"  → {name}: {len(sentences)} phrase(s)")
    TMP_DIR.mkdir(exist_ok=True)
    sentence_paths = []
    for i, sent in enumerate(sentences):
        sp = TMP_DIR / f"{name}_{i:02d}.wav"
        tts.tts_to_file(text=sent, speaker=VOICE, language=LANG, file_path=str(sp))
        sentence_paths.append(sp)
    out_path = OUT_DIR / f"{name}.wav"
    concat_wavs_with_silence(sentence_paths, out_path,
                             inter_silence=INTER_SENTENCE_SILENCE, pad=PAD_SECONDS)
    for p in sentence_paths:
        p.unlink()


def main():
    print(f"Loading XTTS-v2 (voice: {VOICE}, lang: {LANG})…")
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2",
              progress_bar=False, gpu=False)

    for name, text in SEGMENTS:
        out_path = OUT_DIR / f"{name}.wav"
        if out_path.exists():
            print(f"  skip  {out_path.name}")
            continue
        generate_segment(name, text, tts)

    if TMP_DIR.exists():
        try:
            TMP_DIR.rmdir()
        except OSError:
            pass
    print(f"\nOK : 5 wav prêts dans {OUT_DIR} (phrase-par-phrase + padding)")


if __name__ == "__main__":
    main()
