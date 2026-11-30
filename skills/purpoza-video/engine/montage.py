"""Pubs Purpoza verticales 9:16 : sous-titres + motion posé sur l'image + musique + sons + outro logo.
Moteur commun ; ce qui est propre à chaque pub (animations, corrections de transcription) est dans <projet>/pubs/NN.py.
Le dérush (fait avant, skill « derush ») n'est jamais recoupé ici. Charte Purpoza : #C5FC50 / #282828, Archivo, aucun arrondi.
Validé par Ben sur la pub 14 (30 nov. 2026), sous-titres à la hauteur qu'il a tracée.

Dossier projet (un par campagne) :
  derush/NN.mp4      vidéo dérushée 9:16 (entrée, jamais modifiée)
  cuts/NN.json       plans du dérush {"keep": [[début, fin], …]} (facultatif : « montage.py <projet> NN cuts » le crée)
  pubs/NN.py         animations de la pub (voir exemples/)
  screens/           captures de comptes pub (privées, jamais sur GitHub)
Usage (python du skill : ~/.claude/skills/purpoza-video/.venv/bin/python) :
  montage.py <projet> NN transcribe      -> plan/NN.json (Whisper mot à mot)
  montage.py <projet> NN cuts            -> cuts/NN.json (si le dérush n'a pas de fichier de coupes)
  montage.py <projet> NN frames 2 17 27  -> frames/NN_t_XXX.png (images de contrôle)
  montage.py <projet> NN audio           -> cache/NN-mix.wav (voix −15 LUFS + musique + sons)
  montage.py <projet> NN render          -> rendu/NN - Purpoza.mp4
  montage.py <projet> NN livrer          -> ~/Downloads/Purpoza ad NN - 9x16.mp4
"""
import functools, glob, json, os, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SKILL = Path(__file__).resolve().parent.parent
ASSETS = SKILL / "assets"
HERE = Path(sys.argv[1]).expanduser().resolve()      # dossier projet
NUM = sys.argv[2]
for d in ("plan", "cache", "frames", "rendu", "cuts"):
    (HERE / d).mkdir(parents=True, exist_ok=True)
SRC = next(iter(sorted((HERE / "derush").glob(f"{NUM}.*"))), None)
assert SRC, f"vidéo dérushée introuvable : {HERE}/derush/{NUM}.mp4"
CUTS = HERE / f"cuts/{NUM}.json"
OUT = HERE / f"rendu/{NUM} - Purpoza.mp4"
SCREENS = HERE / "screens"
LOGO = ASSETS / "brand/logo-purpoza-vert.png"
WHISPER = Path(os.environ.get("WHISPER_MODEL", "~/.cache/whisper/ggml-large-v3-turbo.bin")).expanduser()
W, H, FPS = 1080, 1920, 30          # calque d'animation à 30 i/s, posé sur la vidéo d'origine (30 ou 60 i/s, gardée telle quelle)
_probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate,width,height:format=duration",
                         "-of", "json", str(SRC)], capture_output=True, text=True, check=True)
_probe = json.loads(_probe.stdout)
SRC_FPS = _probe["streams"][0]["r_frame_rate"]       # ex. « 30/1 » ou « 30000/1001 », passé tel quel à ffmpeg
SCALE = "" if (_probe["streams"][0]["width"], _probe["streams"][0]["height"]) == (W, H) else f"scale={W}:{H}:flags=lanczos,"   # 4K -> 1080×1920
LIME, DARK, WHITE = (197, 252, 80), (40, 40, 40), (255, 255, 255)

# ---------------------------------------------------------------- temps
CUT_END = float(_probe["format"]["duration"])  # durée du dérush
SEGS = json.load(open(CUTS))["keep"] if CUTS.exists() else [[0, CUT_END]]   # plans : servent seulement au léger zoom alterné
OUTRO = 2.4
DUR = CUT_END + OUTRO
STARTS = np.cumsum([0] + [e - s for s, e in SEGS])
assert abs(STARTS[-1] - CUT_END) < 0.5, STARTS[-1]   # garde-fou : les plans de Jarvis correspondent bien au fichier
ZOOM, FACE_Y = 1.08, 900                       # un plan sur deux resserré de 8 % sur le visage (cache les coupes), sans retouche couleur
BASE_ZOOM = 1.0                                # une pub peut resserrer tous ses plans (ex. objet gênant dans un coin) ; recadrage pur


def zoom_of(i):
    return BASE_ZOOM * (ZOOM if i % 2 else 1.0)


# ---------------------------------------------------------------- dessin
@functools.lru_cache(None)
def font(weight, size):
    f = ImageFont.truetype(str(ASSETS / "brand/Archivo-var.ttf"), int(size))
    f.set_variation_by_axes([weight])
    return f


def bez(x1, y1, x2, y2):
    def f(t):
        t = min(1.0, max(0.0, t))
        lo, hi = 0.0, 1.0
        for _ in range(22):
            m = (lo + hi) / 2
            x = 3 * (1 - m) ** 2 * m * x1 + 3 * (1 - m) * m * m * x2 + m ** 3
            lo, hi = (m, hi) if x < t else (lo, m)
        m = (lo + hi) / 2
        return 3 * (1 - m) ** 2 * m * y1 + 3 * (1 - m) * m * m * y2 + m ** 3
    return f


ENTER, EXIT, MOVE = bez(.16, 1, .3, 1), bez(.7, 0, .84, 0), bez(.37, 0, .56, 1)


def prog(t, t0, d, ease=ENTER):
    return 0.0 if t <= t0 else (ease((t - t0) / d) if d > 0 else 1.0)


STYLE = {"dark": (DARK, WHITE), "lime": (LIME, DARK), "white": (WHITE, DARK)}   # fond, texte (jamais de vert en texte sur du blanc)
PAD_X, LINE_H, GAP, SIZE, MAXW = 30, 92, 12, 56, 980


def fit(text, size, maxw):
    while font(700, size).getlength(text) + 2 * PAD_X > maxw and size > 24:
        size -= 2
    return size


@functools.lru_cache(None)
def block(text, style, size, h, check=False):
    """aplat net (aucun arrondi) + texte Archivo ; check = carré à droite où la coche viendra se tracer"""
    bg, ink = STYLE[style]
    f = font(700, size)
    cw = h - 24 if check else 0
    w = int(f.getlength(text) + 2 * PAD_X + (cw + 18 if check else 0))
    im = Image.new("RGBA", (w, h), bg + (255,))
    d = ImageDraw.Draw(im)
    d.text((PAD_X, h / 2), text, font=f, fill=ink, anchor="lm")
    if check:
        x0 = w - PAD_X // 2 - cw
        d.rectangle([x0, 12, x0 + cw, 12 + cw], fill=LIME if style == "dark" else DARK)
    return im


def tick(im, x0, y0, s, k, col=LIME):
    """coche en carrés, tracée progressivement (k de 0 à 1)"""
    if k <= 0:
        return
    d = ImageDraw.Draw(im)
    c = s / 8
    pts = ((1.8, 4.2), (2.7, 5.1), (3.6, 6.0), (4.5, 5.1), (5.4, 4.2), (6.3, 3.3), (7.2, 2.4))
    for px, py in pts[: max(1, int(len(pts) * k + 0.5))]:
        d.rectangle([x0 + (px - .5) * c, y0 + (py - .5) * c, x0 + (px + .5) * c, y0 + (py + .5) * c], fill=col)


def reveal(dst, src, x, y, k, a=1.0):
    """entrée « volet » de gauche à droite + légère montée ; a = opacité (sortie)"""
    if k <= 0 or a <= 0:
        return
    part = src.crop((0, 0, max(1, int(src.width * k)), src.height))
    if a < 1:
        part.putalpha(part.getchannel("A").point(lambda v: int(v * a)))
    dst.alpha_composite(part, (int(x), int(y + (1 - k) * 16)))


# ---------------------------------------------------------------- éléments (ses mots, temps de sortie)
EL = []      # (t_in, t_out, fonction(im, t, a))
CUES = []    # (temps, son, gain)
TOP = 190    # les cartes vivent dans le ciel, au-dessus de sa tête


def stack(t_in, t_out, lines, top=TOP, size=SIZE, lh=LINE_H):
    """pile de lignes centrées ; ligne = [(texte, style, t, t_coche ou None), …] (plusieurs aplats côte à côte)"""
    rows = []
    for segs in lines:
        sz = size
        while True:      # une ligne de plusieurs aplats rétrécit jusqu'à tenir dans la largeur utile
            bl = [(block(tx, st, fit(tx, sz, MAXW), lh, ck is not None), st, t, ck) for tx, st, t, ck in segs]
            if sum(b.width for b, *_ in bl) + GAP * (len(bl) - 1) <= MAXW or sz <= 28:
                break
            sz -= 2
        rows.append(bl)
        for _, _, t, ck in bl:
            CUES.append((t - 0.05, "soft-pop-sfx", 0.10))
            if ck is not None:
                CUES.append((ck, "ipad_click", 0.12))

    def draw(im, t, a):
        y = top
        for bl in rows:
            x = (W - (sum(b.width for b, _, _, _ in bl) + GAP * (len(bl) - 1))) / 2
            for b, st, t0, ck in bl:
                k = prog(t, t0 - 0.1, 0.35, MOVE)
                if ck is not None and k > 0:
                    b, cw = b.copy(), lh - 24
                    tick(b, b.width - PAD_X // 2 - cw, 12, cw, prog(t, ck, 0.25), DARK if st == "dark" else LIME)
                reveal(im, b, x, y, k, a)
                x += b.width + GAP
            y += lh + GAP
    EL.append((t_in, t_out, draw))


def search(t_in, t_out, query, t0, t1, t_ad):
    """barre de recherche (texte tapé lettre après lettre) puis votre annonce qui ressort"""
    CUES.extend([(t_in - 0.05, "soft-pop-sfx", 0.10), (t0, "phone-typing", 0.05), (t_ad - 0.05, "pop-up-notify-smooth-modern-332448.mp3", 0.10)])
    bw, bh = 960, 236
    ad = [block("Annonce", "lime", 46, 84), block("Votre entreprise", "dark", 46, 84)]
    f = font(600, 46)

    def draw(im, t, a):
        box = Image.new("RGBA", (bw, bh), WHITE + (255,))
        d = ImageDraw.Draw(box)
        d.rectangle([0, 0, bw - 1, 56], fill=DARK)
        d.text((26, 28), "Recherche", font=font(700, 32), fill=WHITE, anchor="lm")
        n = int(len(query) * min(1, max(0, (t - t0) / (t1 - t0))))
        lines, cur = [], ""
        for wd in query[:n].split(" "):        # retour à la ligne simple
            if cur and f.getlength(cur + " " + wd) > bw - 60:
                lines.append(cur)
                cur = wd
            else:
                cur = (cur + " " + wd).strip()
        lines.append(cur)
        for i, ln in enumerate(lines[-2:]):
            d.text((28, 112 + i * 62), ln, font=f, fill=DARK, anchor="lm")
        if t < t1 or int(t * 2.5) % 2 == 0:   # curseur de saisie qui clignote une fois la phrase tapée
            cx, cy = 28 + f.getlength(lines[-1]) + 4, 112 + (min(len(lines), 2) - 1) * 62
            d.rectangle([cx, cy - 25, cx + 4, cy + 25], fill=DARK)
        x0 = (W - bw) / 2
        reveal(im, box, x0, TOP, prog(t, t_in - 0.1, 0.35, MOVE), a)
        x = x0
        for b in ad:
            reveal(im, b, x, TOP + bh + GAP, prog(t, t_ad - 0.1, 0.35, MOVE), a)
            x += b.width + GAP
    EL.append((t_in, t_out, draw))


def video_card(t_in, t_out, title, sub):
    CUES.append((t_in - 0.05, "soft-pop-sfx", 0.10))
    cw, ch = 900, 170
    card = Image.new("RGBA", (cw, ch), DARK + (255,))
    d = ImageDraw.Draw(card)
    d.rectangle([24, 24, 146, 146], fill=LIME)
    d.polygon([(70, 55), (70, 115), (118, 85)], fill=DARK)          # bouton lecture
    d.text((176, 66), title, font=font(800, 54), fill=WHITE, anchor="lm")
    d.text((176, 122), sub, font=font(500, fit(sub, 36, cw - 150)), fill=(205, 205, 205), anchor="lm")

    def draw(im, t, a):
        reveal(im, card, (W - cw) / 2, TOP, prog(t, t_in - 0.1, 0.4, MOVE), a)
    EL.append((t_in, t_out, draw))


@functools.lru_cache(None)
def cursor(w):
    im = Image.open(ASSETS / "brand/cursor.png").convert("RGBA")
    return im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)


def button(t_in, t_out, text, t_click, sub=None):
    CUES.extend([(t_in - 0.05, "soft-pop-sfx", 0.10), (t_click, "universfield-computer-mouse-click", 0.25)])
    b = block(text, "lime", 56, 120)
    sub = block(sub, "dark", 34, 64) if sub else None

    def draw(im, t, a):
        x0, y0 = (W - b.width) / 2, TOP + 20
        kc = prog(t, t_click, 0.12) * (1 - prog(t, t_click + 0.12, 0.25))      # léger enfoncement au clic
        bb = b if kc <= 0 else b.resize((int(b.width * (1 - 0.05 * kc)), int(b.height * (1 - 0.05 * kc))), Image.LANCZOS)
        reveal(im, bb, x0 + (b.width - bb.width) / 2, y0 + (b.height - bb.height) / 2, prog(t, t_in - 0.1, 0.35, MOVE), a)
        if sub:
            reveal(im, sub, (W - sub.width) / 2, y0 + b.height + GAP, prog(t, t_in + 2.2, 0.35, MOVE), a)
        km = prog(t, t_click - 0.9, 0.8, MOVE)                                 # le curseur arrive puis clique
        if km > 0:
            c = cursor(64 if kc <= 0 else int(64 * (1 - 0.15 * kc)))
            if a < 1:
                c = c.copy()
                c.putalpha(c.getchannel("A").point(lambda v: int(v * a)))
            im.alpha_composite(c, (int(x0 + b.width * 0.7 + (1 - km) * 260), int(y0 + 70 + (1 - km) * 180)))
    EL.append((t_in, t_out, draw))


@functools.lru_cache(None)
def screen(name, crop, w):
    """capture client recadrée sur les chiffres, cadre anthracite (aucun arrondi)"""
    im = Image.open(SCREENS / name).convert("RGB").crop(crop)
    im = im.resize((w - 16, int((w - 16) * im.height / im.width)), Image.LANCZOS)
    out = Image.new("RGBA", (w, im.height + 16), DARK + (255,))
    out.paste(im, (8, 8))
    return out


# captures de comptes pub : chaque pub les déclare dans pubs/NN.py, ex.
#   SHOTS["virage"] = ("screen-2.png", (1559, 500, 2716, 1056))   # fichier dans <projet>/screens/, recadrage (gauche, haut, droite, bas)
# recadrer sur les colonnes de résultats : nom du compte et des campagnes exclus, texte lisible sur téléphone
SHOTS = {}


def shot(t_in, t_out, key, label=None, w=980):
    """preuve : capture d'un compte publicitaire, étiquette verte optionnelle au-dessus"""
    CUES.append((t_in - 0.05, "soft-pop-sfx", 0.10))
    tag = block(label, "lime", 44, 76) if label else None

    def draw(im, t, a):
        y = TOP
        if tag:
            reveal(im, tag, (W - w) / 2, y, prog(t, t_in - 0.1, 0.35, MOVE), a)
            y += tag.height + GAP
        reveal(im, screen(*SHOTS[key], w), (W - w) / 2, y, prog(t, t_in + 0.1, 0.45, MOVE), a)
    EL.append((t_in, t_out, draw))


# ---------------------------------------------------------------- sous-titres (ses mots, fautes de transcription corrigées)
FIX = {"ChadGPT": "ChatGPT", "ads": "Ads", "Méta": "Meta", "méta": "Meta", "1000": "1 000"}   # corrections communes ; chaque pub complète
PAIRS = []


def load_words():
    """whisper -ml 1 coupe parfois un mot : un jeton sans espace devant prolonge le mot précédent"""
    w = []
    for a, b, tx in json.load(open(HERE / f"plan/{NUM}.json")):
        s = tx.strip()
        if not s or s.startswith("["):
            continue
        if tx.startswith(" ") or not w:
            w.append([a, b, s])
        else:
            w[-1][2] += s
            w[-1][1] = b
    out, i = [], 0
    while i < len(w):
        for old, new in PAIRS:
            seg = w[i:i + len(old)]
            if tuple(x[2].rstrip(",.") for x in seg) == old:
                a, b, tail = seg[0][0], seg[-1][1], seg[-1][2][len(old[-1]):]
                st = (b - a) / len(new)
                out += [[a + j * st, a + (j + 1) * st, nw + (tail if j == len(new) - 1 else "")] for j, nw in enumerate(new)]
                i += len(old)
                break
        else:
            out.append(w[i])
            i += 1
    res = []
    for a, b, s in out:
        core = s.rstrip(",.?!")
        res.append((a, b, FIX.get(core, core) + s[len(core):]))
    return res


def build_lines(maxc=22):
    lines, cur, n = [], [], 0
    for a, b, s in load_words():
        word = s.rstrip(",.!")
        if cur and n + len(word) + 1 > maxc:
            lines.append(cur)
            cur, n = [], 0
        cur.append((a, b, word))
        n += len(word) + 1
        if s[-1] in ".?!" or (s[-1] == "," and n > 10):
            lines.append(cur)
            cur, n = [], 0
    if cur:
        lines.append(cur)
    return lines


if (HERE / f"pubs/{NUM}.py").exists():
    exec(compile((HERE / f"pubs/{NUM}.py").read_text(), f"pubs/{NUM}.py", "exec"))   # animations + corrections propres à la pub
if (HERE / f"plan/{NUM}.json").exists():
    LINES = build_lines()
else:
    LINES = [[(0, 1, "")]]
SUB_Y, SUB_S = 1700, 54   # hauteur choisie par Ben sur sa capture (trait rouge), 30 nov.


def subtitle(im, t):
    for i, ln in enumerate(LINES):
        end = min(LINES[i + 1][0][0] if i + 1 < len(LINES) else 1e9, ln[-1][1] + 0.5, CUT_END - 0.3)
        if ln[0][0] - 0.05 <= t < end:
            f = font(700, SUB_S)
            sp = f.getlength(" ")
            ws = [f.getlength(w) for _, _, w in ln]
            tw = sum(ws) + sp * (len(ws) - 1)
            d = ImageDraw.Draw(im)
            x = (W - tw) / 2
            d.rectangle([x - 22, SUB_Y - 46, x + tw + 22, SUB_Y + 46], fill=DARK + (235,))
            cur = max([j for j, (a, _, _) in enumerate(ln) if a - 0.05 <= t], default=-1)
            for j, ((a, b, w), wd) in enumerate(zip(ln, ws)):
                if j == cur:
                    d.rectangle([x - 8, SUB_Y - 38, x + wd + 8, SUB_Y + 38], fill=LIME + (255,))
                d.text((x, SUB_Y), w, font=f, fill=DARK if j == cur else WHITE, anchor="lm")
                x += wd + sp
            return


# ---------------------------------------------------------------- image complète du calque
@functools.lru_cache(None)
def logo(w):
    im = Image.open(LOGO).convert("RGBA")
    return im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)


ORDER = np.random.default_rng(7).permutation((W // 60) * (H // 60))


def outro(im, t):
    """grille de carrés anthracite qui recouvre l'image, puis le cygne Purpoza"""
    k = prog(t, CUT_END - 0.45, 0.45, MOVE)
    d = ImageDraw.Draw(im)
    if k > 0.995:
        d.rectangle([0, 0, W, H], fill=DARK + (255,))
    else:
        for idx in ORDER[: int(len(ORDER) * k)]:
            x, y = idx % (W // 60) * 60, idx // (W // 60) * 60
            d.rectangle([x, y, x + 59, y + 59], fill=DARK + (255,))
    kl = prog(t, CUT_END + 0.1, 0.6)
    if kl > 0:
        lg = logo(420).copy()
        lg.putalpha(lg.getchannel("A").point(lambda v: int(v * kl)))
        im.alpha_composite(lg, ((W - lg.width) // 2, int((H - lg.height) / 2 + (1 - kl) * 24)))
    return im


def overlay(t):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for t_in, t_out, fn in EL:
        if t_in - 0.15 <= t < t_out:
            fn(im, t, 1 - prog(t, t_out - 0.3, 0.3, EXIT))
    subtitle(im, t)
    if t >= CUT_END - 0.45:
        outro(im, t)
    return im


# ---------------------------------------------------------------- vidéo
def run(cmd):
    subprocess.run(cmd, check=True)


def seg_filter():
    """chaque plan de Jarvis, un sur deux resserré de 8 % sur le visage ; recadrage pur, puis dernière image figée sous l'outro"""
    n, parts = len(SEGS), []
    for i in range(n):
        a, b = STARTS[i], (STARTS[i + 1] if i + 1 < n else CUT_END + 1)
        ch, cw = int(H / zoom_of(i)) // 2 * 2, int(W / zoom_of(i)) // 2 * 2
        assert zoom_of(i) == 1 or (0 <= FACE_Y - ch // 2 and FACE_Y + ch // 2 <= H), "le recadrage sort de l'image"
        z = f",crop={cw}:{ch}:{(W - cw) // 2}:{FACE_Y - ch // 2},scale={W}:{H}:flags=lanczos" if zoom_of(i) > 1 else ""
        parts.append(f"[s{i}]trim={a:.4f}:{b:.4f},setpts=PTS-STARTPTS{z}[v{i}];")
    return (f"[0:v]{SCALE}split={n}" + "".join(f"[s{i}]" for i in range(n)) + ";" + "".join(parts)
            + "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,tpad=stop_mode=clone:stop_duration={OUTRO + 1}[b];")


def base_frame(t):
    i = int(np.searchsorted(STARTS, t, side="right") - 1)
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{min(t, CUT_END - 0.05):.3f}", "-i", str(SRC), "-frames:v", "1",
                        *(["-vf", SCALE.rstrip(",")] if SCALE else []), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    im = Image.fromarray(np.frombuffer(p.stdout, np.uint8).reshape(H, W, 3)).convert("RGBA")
    if i < len(SEGS) and zoom_of(i) > 1:
        ch, cw = int(H / zoom_of(i)), int(W / zoom_of(i))
        im = im.crop(((W - cw) // 2, FACE_Y - ch // 2, (W - cw) // 2 + cw, FACE_Y + ch // 2)).resize((W, H), Image.LANCZOS)
    return im


def do_frames(ts):
    for t in ts:
        im = base_frame(t)
        im.alpha_composite(overlay(t))
        im.convert("RGB").save(HERE / f"frames/{NUM}_t_{t:06.1f}.png")


TAGS = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]


def do_render():
    n = int(round(DUR * FPS))
    script = HERE / f"cache/{NUM}-filtre.txt"
    script.write_text(seg_filter() + "[1:v]scale=in_range=full:out_color_matrix=bt709:out_range=tv,format=yuva420p[o];"
                      "[b][o]overlay=eof_action=endall,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,format=yuv420p[v]")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", str(SRC),
                            "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", str(HERE / f"cache/{NUM}-mix.wav"),
                            "-/filter_complex", str(script), "-map", "[v]", "-map", "2:a", "-r", SRC_FPS,
                            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", *TAGS,
                            "-c:a", "aac", "-b:a", "256k", "-t", f"{DUR:.3f}", "-movflags", "+faststart", str(OUT)],
                           stdin=subprocess.PIPE)
    for i in range(n):
        enc.stdin.write(overlay(i / FPS).tobytes())
        if i % 300 == 0:
            print(f"{i / FPS:.0f}/{DUR:.0f} s", flush=True)
    enc.stdin.close()
    assert enc.wait() == 0


# ---------------------------------------------------------------- son
SR = 48000


def decode(path, *pre):
    p = subprocess.run(["ffmpeg", "-v", "error", *pre, "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                       capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).reshape(-1, 2).copy()


@functools.lru_cache(None)
def sfx(prefix):
    a = decode(sorted(glob.glob(str(ASSETS / f"sfx/{glob.escape(prefix)}*")))[0])[: int(1.2 * SR)]
    a /= np.abs(a).max() + 1e-9
    fo = min(len(a), int(0.05 * SR))
    a[-fo:] *= np.linspace(1, 0, fo)[:, None]
    return a


_mus = sorted((ASSETS / "musique").glob("*.mp3")) + sorted((ASSETS / "musique").glob("*.wav"))
MUSIC = Path(os.environ["MUSIC"]) if "MUSIC" in os.environ else (_mus[0] if _mus else None)
MUSIC_START = "3.70" if MUSIC and "MENUBUMP002" in MUSIC.name else "0"   # le morceau maison démarre à 3,70 s (avant : silence)


def do_audio():
    assert MUSIC, f"aucune musique dans {ASSETS}/musique (voir assets/README.md)"
    n = int(DUR * SR)
    mix = np.zeros((n, 2), np.float32)
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(SRC), "-af", "loudnorm=I=-15:TP=-1.5:LRA=7",
                        "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True)
    v = np.frombuffer(p.stdout, np.float32).reshape(-1, 2)[:n]
    mix[: len(v)] += v
    one = decode(MUSIC, "-ss", MUSIC_START)[: -int(0.5 * SR)]
    loop, xf = one.copy(), int(1.5 * SR)
    while len(loop) < n:                                   # bouclée en fondu enchaîné si la pub dépasse le morceau
        r = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
        loop = np.concatenate([loop[:-xf], loop[-xf:] * (1 - r) + one[:xf] * r, one[xf:]])
    mu = loop[:n].copy()
    fo = int(2.0 * SR)
    mu[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)[:, None]
    win = int(0.05 * SR)
    env = np.sqrt(np.convolve((v ** 2).mean(1), np.ones(win) / win, "same"))
    duck = np.convolve(np.minimum(1, env / 0.05), np.ones(int(0.3 * SR)) / int(0.3 * SR), "same")
    gain = np.full(len(mu), 0.08, np.float32)
    gain[: len(duck)] *= 1 - 0.4 * duck[: len(mu)]        # 8 % sans voix, ~5 % sous la voix (niveau de la VSL de Noah)
    mix += mu * gain[:, None]
    for t, pre, g in CUES + [(CUT_END - 0.45, "simple-whoosh-382724", 0.10), (CUT_END + 0.1, "button-202966", 0.08)]:
        i = int(max(0, t) * SR)
        s = (sfx(pre) * g)[: max(0, n - i)]
        mix[i: i + len(s)] += s
    mix = np.clip(mix, -0.89, 0.89)
    raw = HERE / f"cache/{NUM}-mix.raw"
    raw.write_bytes(mix.astype("<f4").tobytes())
    run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(raw), str(HERE / f"cache/{NUM}-mix.wav")])
    raw.unlink()


assert LINES and all(t_in < t_out for t_in, t_out, _ in EL)    # garde-fou : chaque animation a une durée

def do_cuts():
    """repère les coupes d'un dérush sans fichier de Jarvis (saut d'image > 0,04 : les jump cuts d'un plan fixe vont de 0,03 à 0,09) ; plans contigus, au moins 1 s"""
    p = subprocess.run(["ffmpeg", "-i", str(SRC), "-an", "-vf", "scale=270:-1,select='gt(scene,0.04)',showinfo", "-f", "null", "-"],
                       capture_output=True, text=True)
    ts = [float(x.split("pts_time:")[1].split()[0]) for x in p.stderr.splitlines() if "pts_time:" in x]
    cuts = []
    for t in ts:
        if t - (cuts[-1] if cuts else 0) >= 1.0 and CUT_END - t >= 1.0:
            cuts.append(t)
    bounds = [0.0] + cuts + [CUT_END]
    json.dump({"keep": [[a, b] for a, b in zip(bounds, bounds[1:])]}, open(CUTS, "w"))
    print(len(cuts), "coupes")


def do_transcribe():
    """Whisper medium, mot à mot (-ml 1), sur la voix 16 kHz ; sortie [[début, fin, jeton], …] en secondes"""
    wav, js = HERE / f"cache/{NUM}-16k.wav", HERE / f"cache/{NUM}-whisper"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC), "-ac", "1", "-ar", "16000", str(wav)])
    subprocess.run(["whisper-cli", "-m", str(WHISPER), "-l", "fr", "-ml", "1", "-sow", "-ojf",
                    "-of", str(js), "-f", str(wav), "-t", "6"], check=True, capture_output=True)
    seg = json.load(open(f"{js}.json"))["transcription"]
    json.dump([[s["offsets"]["from"] / 1000, s["offsets"]["to"] / 1000, s["text"]] for s in seg],
              open(HERE / f"plan/{NUM}.json", "w"), ensure_ascii=False)
    wav.unlink()


if __name__ == "__main__":
    cmd = sys.argv[3]
    if cmd == "frames":
        do_frames([float(x) for x in sys.argv[4:]])
    elif cmd == "cuts":
        do_cuts()
    elif cmd == "transcribe":
        do_transcribe()
    elif cmd == "audio":
        do_audio()
    elif cmd == "render":
        do_render()
    elif cmd == "livrer":            # seulement après verifier.sh et le contrôle des images
        dst = Path.home() / f"Downloads/Purpoza ad {NUM} - 9x16.mp4"
        shutil.copy2(OUT, dst)
        print(dst)
    else:
        sys.exit(f"commande inconnue : {cmd} (transcribe, cuts, frames, audio, render, livrer)")
