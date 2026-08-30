"""Mux musique de fond dans flappy_neat_draft.mp4 avec ducking automatique.

La musique est jouée à -10 dB de base. Quand la voix off parle, elle baisse à
-20 dB (sidechain compression). Si la musique est plus courte que la vidéo,
elle est loopée. Si plus longue, elle est tronquée et fade out sur la fin.

Lancer :
    python src/add_music.py music/bg.mp3
ou :
    python src/add_music.py music/bg.mp3 --out flappy_neat_with_music.mp4
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_VIDEO = ROOT / "flappy_neat_draft.mp4"
DEFAULT_OUT = ROOT / "flappy_neat_draft_with_music.mp4"


def find_ffmpeg():
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        raise RuntimeError("ffmpeg introuvable")


def video_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


def mux(video, music, out, music_db, fade_out):
    ffmpeg = find_ffmpeg()
    music_gain = 10 ** (music_db / 20.0)
    dur = video_duration(video)
    fade_start = max(0.0, dur - fade_out)
    chain = (
        f"[1:a]aloop=loop=-1:size=2e9,volume={music_gain:.3f},"
        f"afade=t=out:st={fade_start:.3f}:d={fade_out}[bg];"
        f"[0:a]asplit=2[voice_main][voice_sc];"
        f"[bg][voice_sc]sidechaincompress=threshold=0.04:ratio=8:attack=15:release=350:makeup=1[bg_ducked];"
        f"[voice_main][bg_ducked]amix=inputs=2:duration=first:dropout_transition=0[a]"
    )
    cmd = [ffmpeg, "-y", "-loglevel", "error",
           "-i", str(video),
           "-i", str(music),
           "-filter_complex", chain,
           "-map", "0:v", "-map", "[a]",
           "-c:v", "copy",
           "-c:a", "aac", "-b:a", "192k",
           "-shortest",
           str(out)]
    print(">>", " ".join(str(c) for c in cmd[:5]), "...")
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("music", help="Chemin vers le fichier musique (mp3/wav)")
    ap.add_argument("--video", default=str(DEFAULT_VIDEO), help="Vidéo source")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="Vidéo de sortie")
    ap.add_argument("--db", type=float, default=-10.0,
                    help="Volume de la musique en dB (default: -10, soit ~30%% du max)")
    ap.add_argument("--fade-out", type=float, default=1.5,
                    help="Durée du fade out final en secondes")
    args = ap.parse_args()

    music = Path(args.music).expanduser().resolve()
    video = Path(args.video).expanduser().resolve()
    out = Path(args.out).expanduser().resolve()
    if not music.is_file():
        sys.exit(f"Musique introuvable : {music}")
    if not video.is_file():
        sys.exit(f"Vidéo introuvable : {video}")

    print(f"video : {video.name}")
    print(f"music : {music.name} (gain {args.db} dB, fade out {args.fade_out}s)")
    mux(video, music, out, args.db, args.fade_out)
    print(f"\nOK : {out}")


if __name__ == "__main__":
    main()
