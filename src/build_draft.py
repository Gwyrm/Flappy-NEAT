import os
import sys
import wave
import shutil
import subprocess
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


ROOT = Path(__file__).resolve().parent.parent
REPLAYS = ROOT / "replays"
DRAFT_DIR = ROOT / "draft"
DRAFT_DIR.mkdir(exist_ok=True)
FINAL = ROOT / "flappy_neat_draft.mp4"

W, H = 1080, 1920
CAP_W, CAP_H = 1000, 280
SAY_RATE = 165

SEGMENTS = [
    {
        "name": "hook",
        "text": "Cette IA joue à Flappy Bird avec un seul neurone. Pas un million, juste un seul.",
        "caption": "1 seul neurone.\nPas un million.",
        "video": REPLAYS / "gen_99_seed42.mp4",
    },
    {
        "name": "act1",
        "text": "On crée cent oiseaux artificiels, qui jouent en parallèle. Les premières générations s'écrasent presque immédiatement, à peine quelques tuyaux franchis.",
        "caption": "Premières générations.\nÀ peine quelques tuyaux franchis.",
        "video": REPLAYS / "gen_01_seed42.mp4",
    },
    {
        "name": "act2",
        "text": "On garde les meilleurs, et cent nouveaux oiseaux naissent, un peu modifiés. La progression se fait par paliers : à la vingt-troisième génération, à la trente-huitième, et le plus gros saut à la cinquante-huitième.",
        "caption": "Paliers : gen 23, 38, 58.\nLa courbe explose.",
        "video": REPLAYS / "gen_58_seed42.mp4",
        "overlay": {"image": ROOT / "progression.png", "start_ratio": 0.40, "end_ratio": 0.95, "width": 920},
    },
    {
        "name": "act3",
        "text": "Voilà son cerveau au complet. On lui a donné trois informations : la hauteur du trou, sa position, et la distance au tuyau. Mais elle utilise surtout les deux premières. La distance, elle s'en sert dix fois moins.",
        "caption": "3 infos données.\n2 utilisées à fond, 1 dix fois moins.",
        "video": REPLAYS / "gen_99_seed42.mp4",
    },
    {
        "name": "cta",
        "text": "Un humain entraîné peut faire mieux, c'est vrai. Mais lui a quatre-vingt-six milliards de neurones. Elle, elle se contente de trois règles.",
        "caption": "Humain : 86 milliards de neurones.\nElle : 3 règles.",
        "video": REPLAYS / "gen_99_seed42.mp4",
    },
]

FFMPEG = None
VOICE = None


def find_ffmpeg():
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        raise RuntimeError("ffmpeg introuvable")


def find_fr_voice():
    out = subprocess.run(["say", "-v", "?"], capture_output=True, text=True, check=True).stdout
    preferred = ["Thomas", "Aurelie", "Audrey", "Amelie", "Jacques", "Eddy", "Flo"]
    available = [line.split()[0] for line in out.splitlines() if "fr_FR" in line]
    for p in preferred:
        if p in available:
            return p
    if available:
        return available[0]
    raise RuntimeError("Aucune voix française trouvée pour `say`")


def run(cmd):
    short = " ".join(str(c) for c in cmd[:6])
    print(f">> {short} ...")
    subprocess.run(cmd, check=True)


def make_audio(text, out_wav):
    if out_wav.exists():
        print(f"     audio: {out_wav.name} (existant, skip)")
        return
    aiff = out_wav.with_suffix(".aiff")
    subprocess.run(["say", "-v", VOICE, "-r", str(SAY_RATE), "-o", str(aiff), text], check=True)
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(aiff),
                    "-ar", "44100", "-ac", "2", str(out_wav)], check=True)
    aiff.unlink()


def export_texts():
    for seg in SEGMENTS:
        (DRAFT_DIR / f"{seg['name']}.txt").write_text(seg["text"], encoding="utf-8")
    print(f"  textes exportés: {DRAFT_DIR}/<name>.txt\n")


def wav_duration(path):
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def make_caption_png(text, out_path):
    fig = plt.figure(figsize=(CAP_W / 100, CAP_H / 100), dpi=100)
    fig.patch.set_alpha(0)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.patch.set_alpha(0)
    box = FancyBboxPatch(
        (0.02, 0.08), 0.96, 0.84,
        boxstyle="round,pad=0.02,rounding_size=0.04",
        facecolor="black", alpha=0.75, edgecolor="none",
        transform=ax.transAxes,
    )
    ax.add_patch(box)
    ax.text(0.5, 0.5, text,
            color="white", fontsize=36, fontweight="bold",
            ha="center", va="center", transform=ax.transAxes, linespacing=1.35)
    plt.savefig(out_path, dpi=100, transparent=True)
    plt.close(fig)


def make_segment(seg, audio, caption_png, duration, out):
    cap_y = H - CAP_H - 140
    common_vargs = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
                    "-c:a", "aac", "-b:a", "192k", "-shortest"]

    inputs = ["-stream_loop", "-1", "-t", f"{duration:.3f}", "-i", str(seg["video"])]
    inputs += ["-i", str(audio)]
    inputs += ["-loop", "1", "-t", f"{duration:.3f}", "-i", str(caption_png)]

    chain = (
        f"[0:v]split=2[fg][bgsrc];"
        f"[bgsrc]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
        f"gblur=sigma=28,eq=brightness=-0.12:saturation=0.85[bgblur];"
        f"[fg]scale={W}:-1:force_original_aspect_ratio=decrease,setsar=1[fgsm];"
        f"[bgblur][fgsm]overlay=(W-w)/2:(H-h)/2[fitted];"
    )

    if "overlay" in seg:
        ov = seg["overlay"]
        t_start = duration * ov["start_ratio"]
        t_end = duration * ov["end_ratio"]
        ov_w = ov.get("width", 880)
        inputs += ["-loop", "1", "-t", f"{duration:.3f}", "-i", str(ov["image"])]
        chain += (
            f"[3:v]scale={ov_w}:-1[expl];"
            f"[fitted][expl]overlay=(W-w)/2:200:enable='between(t,{t_start:.2f},{t_end:.2f})'[withexpl];"
            f"[withexpl][2:v]overlay=(W-w)/2:{cap_y}[v];"
        )
    else:
        chain += f"[fitted][2:v]overlay=(W-w)/2:{cap_y}[v];"

    fade_out_start = max(0.0, duration - 0.15)
    chain += f"[1:a]afade=t=in:st=0:d=0.12,afade=t=out:st={fade_out_start:.3f}:d=0.12[a]"

    cmd = [FFMPEG, "-y", "-loglevel", "error"] + inputs + [
        "-filter_complex", chain,
        "-map", "[v]", "-map", "[a]",
    ] + common_vargs + [str(out)]
    run(cmd)


def concat_parts(parts, out):
    list_file = DRAFT_DIR / "concat.txt"
    with list_file.open("w") as f:
        for p in parts:
            f.write(f"file '{p.resolve()}'\n")
    cmd = [FFMPEG, "-y", "-loglevel", "error",
           "-f", "concat", "-safe", "0", "-i", str(list_file),
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
           "-c:a", "aac", "-b:a", "192k",
           str(out)]
    run(cmd)


def add_network_banner(in_path, banner_path, out_path, banner_start):
    banner_y = H - CAP_H - 140 - 340
    cmd = [FFMPEG, "-y", "-loglevel", "error",
           "-i", str(in_path),
           "-itsoffset", f"{banner_start:.3f}", "-i", str(banner_path),
           "-filter_complex",
           f"[1:v]scale={W}:-1,fade=t=in:st=0:d=0.4[ban];"
           f"[0:v][ban]overlay=(W-w)/2:{banner_y}:eof_action=pass[v]",
           "-map", "[v]", "-map", "0:a",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
           "-c:a", "copy",
           str(out_path)]
    run(cmd)


def main():
    global FFMPEG, VOICE
    FFMPEG = find_ffmpeg()
    VOICE = find_fr_voice()
    print(f"ffmpeg = {FFMPEG}")
    print(f"voice  = {VOICE} (fallback si wav absent)\n")

    export_texts()

    parts = []
    total = 0.0
    for seg in SEGMENTS:
        audio = DRAFT_DIR / f"{seg['name']}.wav"
        make_audio(seg["text"], audio)
        dur = wav_duration(audio)
        cap_png = DRAFT_DIR / f"{seg['name']}_cap.png"
        make_caption_png(seg["caption"], cap_png)
        seg_video = DRAFT_DIR / f"{seg['name']}.mp4"
        make_segment(seg, audio, cap_png, dur, seg_video)
        parts.append(seg_video)
        total += dur
        print(f"  {seg['name']:>6}: {dur:5.2f}s")

    import json
    durations = {seg["name"]: wav_duration(DRAFT_DIR / f"{seg['name']}.wav") for seg in SEGMENTS}
    (DRAFT_DIR / "segment_durations.json").write_text(json.dumps(durations, indent=2))

    concat_parts(parts, FINAL)

    pne = Path(__file__).resolve().parent / "plot_network_evolution.py"
    subprocess.run([sys.executable, str(pne)], check=True)
    banner = ROOT / "network_evolution.mp4"
    if banner.exists():
        banner_start = durations["hook"] + durations["act1"] + durations["act2"]
        tmp = DRAFT_DIR / "_pre_banner.mp4"
        FINAL.replace(tmp)
        add_network_banner(tmp, banner, FINAL, banner_start)
        tmp.unlink()
        print(f"  + banner apparaît à t={banner_start:.1f}s avec fade-in 0.4s")

    print(f"\n=== {FINAL.name} === ({total:.1f}s)")


if __name__ == "__main__":
    main()
