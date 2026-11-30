#!/usr/bin/env python3
"""Outils du derush : planches visuelles + rendu des coupes.

  derush.py sheets <video> <cuts.json> <dossier>   planches d'images autour de chaque raccord
  derush.py scan   <video> <dossier> [pas_s]       planches de toute la vidéo (1 image / pas_s)
  derush.py render <video> <cuts.json> <sortie.mp4>
  derush.py chunks <video> <dossier>               transcription morceau par morceau (voit les reprises)
  derush.py keep   <chunks.json> <a_retirer> <cuts.json>   une coupe à chaque pause

cuts.json = {"keep": [[debut_s, fin_s], ...]}  (ordre chronologique, jamais réordonné)
"""
import json, os, subprocess, sys

FADE = 0.012  # micro-fondu audio par segment : supprime les clics, invisible à l'oreille


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def duration(video):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "csv=p=0", video])
    return float(out)


def load_keep(path, dur):
    keep = json.load(open(path))["keep"]
    prev = 0.0
    for a, b in keep:  # validation : segments dans la vidéo, chronologiques, sans chevauchement
        assert 0 <= a < b <= dur + 0.05, f"segment hors vidéo : {a}-{b}"
        assert a >= prev - 1e-6, f"segments non chronologiques ou chevauchants à {a}"
        prev = b
    return keep


def sheet(video, times, out_png, label, cols=4):
    """Une planche : une vignette par instant ; timecodes dans <planche>.txt (ffmpeg sans drawtext)."""
    tmp = out_png + "_f"
    os.makedirs(tmp, exist_ok=True)
    for i, t in enumerate(times):
        run(["ffmpeg", "-y", "-ss", f"{max(t, 0):.3f}", "-i", video, "-frames:v", "1",
             "-vf", "scale=480:-2", f"{tmp}/{i:03d}.jpg"])
    cols = min(len(times), cols)
    open(out_png[:-4] + ".txt", "w").write(
        f"{label} — vignettes de gauche à droite, ligne par ligne ({cols} par ligne) :\n"
        + "\n".join(f"{i + 1}. {max(t, 0):.2f}s" for i, t in enumerate(times)) + "\n")
    run(["ffmpeg", "-y", "-pattern_type", "glob", "-i", f"{tmp}/*.jpg",
         "-vf", f"tile={cols}x{(len(times) + cols - 1) // cols}", "-frames:v", "1", out_png])
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)


def cmd_sheets(video, cuts, outdir):
    keep = load_keep(cuts, duration(video))
    os.makedirs(outdir, exist_ok=True)
    for i in range(len(keep) - 1):  # chaque raccord : fin du plan A puis début du plan B
        a_end, b_start = keep[i][1], keep[i + 1][0]
        times = [a_end - 0.5, a_end - 0.2, a_end - 0.04, b_start + 0.04, b_start + 0.2, b_start + 0.5]
        sheet(video, times, f"{outdir}/raccord_{i + 1:03d}.png", f"Raccord {i + 1} (ligne 1 = avant, ligne 2 = après)", cols=3)
    print(f"{len(keep) - 1} planches de raccord dans {outdir}")


def cmd_scan(video, outdir, step=2.0):
    dur = duration(video)
    os.makedirs(outdir, exist_ok=True)
    t, n = 0.0, 0
    while t < dur:
        times = [x for x in (t + k * step for k in range(12)) if x < dur]
        sheet(video, times, f"{outdir}/scan_{n:03d}.png", f"Scan {n}")
        t += 12 * step
        n += 1
    print(f"{n} planches (1 image / {step}s) dans {outdir}")


def cmd_chunks(video, outdir):
    """Coupe la voix à chaque pause ≥ 0,20 s et transcrit CHAQUE morceau seul.
    Whisper d'un bloc efface les reprises (phrase dite 2 fois = écrite 1 fois) : jamais s'y fier."""
    import numpy as np, wave
    model = os.path.expanduser("~/.cache/whisper/ggml-large-v3-turbo.bin")
    os.makedirs(f"{outdir}/chunks", exist_ok=True)
    wav = f"{outdir}/audio.wav"
    run(["ffmpeg", "-y", "-i", video, "-vn", "-ac", "1", "-ar", "16000", wav])
    w = wave.open(wav)
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    n = len(x) // 160  # 10 ms
    db = 20 * np.log10(np.sqrt((x[:n * 160].reshape(n, 160) ** 2).mean(1)) + 1e-9)
    np.save(f"{outdir}/db10ms.npy", db)
    voice = db > max(np.percentile(db, 20) + 12, -50)  # seuil relatif au bruit de fond
    chunks, i = [], 0
    while i < n:
        if not voice[i]:
            i += 1
            continue
        j = last = i
        while j < n and (voice[j] or j - last < 20):
            if voice[j]:
                last = j
            j += 1
        if (last + 1 - i) >= 15:
            chunks.append([i / 100, (last + 1) / 100])
        i = j
    out = []
    for k, (a, b) in enumerate(chunks):
        f = f"{outdir}/chunks/{k:03d}.wav"
        run(["ffmpeg", "-y", "-ss", str(max(a - 0.05, 0)), "-to", str(b + 0.05), "-i", wav, f])
        r = subprocess.run(["whisper-cli", "-m", model, "-l", "fr", "-np", "-nt", "-mc", "0", f],
                           capture_output=True, text=True)
        out.append([round(a, 2), round(b, 2), " ".join(r.stdout.split())])
        print(f"{k:03d} [{a:7.2f}-{b:7.2f}] {out[-1][2]}", flush=True)
    json.dump(out, open(f"{outdir}/chunks.json", "w"), ensure_ascii=False)


def cmd_keep(chunks_json, drop, out, pre=0.06, post=0.09):
    """cuts.json depuis chunks.json : garde chaque morceau (sauf ceux de `drop`, ex. "0,12,30"),
    une coupe à chaque pause. Les coupes à l'intérieur d'un morceau s'ajoutent ensuite à la main."""
    ch = json.load(open(chunks_json))
    drop = {int(d) for d in drop.split(",") if d}
    keep = []
    for k, (a, b, _) in enumerate(ch):
        if k in drop:
            continue
        s, e = a - float(pre), b + float(post)
        if keep and s - keep[-1][1] < 0.05:
            keep[-1][1] = e
        else:
            keep.append([s, e])
    json.dump({"keep": [[round(a, 2), round(b, 2)] for a, b in keep]}, open(out, "w"))
    print(f"{len(keep)} segments → {out}")


def cmd_render(video, cuts, out):
    keep = load_keep(cuts, duration(video))
    parts, labels = [], []
    for i, (a, b) in enumerate(keep):
        d = b - a
        parts.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];"
                     f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,"
                     f"afade=t=in:d={FADE},afade=t=out:st={max(d - FADE, 0)}:d={FADE}[a{i}];")
        labels.append(f"[v{i}][a{i}]")
    graph = "".join(parts) + "".join(labels) + f"concat=n={len(keep)}:v=1:a=1[v][a]"
    gfile = out + ".filter.txt"
    open(gfile, "w").write(graph)
    run(["ffmpeg", "-y", "-i", video, "-/filter_complex", gfile,  # ffmpeg ≥ 7 : lit le graphe depuis un fichier
 "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", out])
    os.remove(gfile)
    expected = sum(b - a for a, b in keep)
    got = duration(out)
    # chaque segment s'arrondit à l'image près : tolérance d'une image par segment
    assert abs(got - expected) < 0.1 + len(keep) / 30, f"durée rendue {got:.2f}s ≠ attendue {expected:.2f}s"
    print(f"OK {out} : {duration(video):.1f}s → {got:.1f}s, {len(keep)} segments")


if __name__ == "__main__":
    c, *a = sys.argv[1:]
    {"sheets": cmd_sheets, "render": cmd_render, "chunks": cmd_chunks, "keep": cmd_keep,
     "scan": lambda v, o, s="2": cmd_scan(v, o, float(s))}[c](*a)
