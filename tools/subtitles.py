"""subtitles.py frames frames_txt words.json : word-by-word subtitles. words.json = [["Why",0.0,0.24],...] (ElevenLabs word times, seconds)."""
import sys, os, json, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, dst, wj = sys.argv[1:4]; W = json.load(open(wj)); os.makedirs(dst, exist_ok=True)
FP = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'; CY = 1270
def font(s):
    f = ImageFont.truetype(FP, s); f.set_variation_by_axes([900]); return f
clean = lambda t: re.sub(r'[.,;:"]+', '', t).upper()
G, cur = [], []
for i, w in enumerate(W):                       # groups of 1-3 words, never across punctuation
    if cur and (len(cur) == 3 or len(' '.join(clean(x[0]) for x in cur + [w])) > 15): G.append(cur); cur = []
    cur.append(w)
    if re.search(r'[.,?!]$', w[0]): G.append(cur); cur = []
if cur: G.append(cur)
def card(g, act, pop):
    L = Image.new('RGBA', (1080, 1920)); sh = Image.new('RGBA', (1080, 1920)); d, ds = ImageDraw.Draw(L), ImageDraw.Draw(sh)
    ws = [clean(w[0]) for w in g]; sz = 112
    while True:
        f = font(sz); gap = sz * 0.42; tw = [d.textlength(t, font=f) for t in ws]
        if sum(tw) + gap * (len(ws) - 1) <= 900 or sz < 60: break
        sz -= 4
    x = (1080 - sum(tw) - gap * (len(ws) - 1)) / 2
    for pas in (0, 1):                          # the active word is drawn last, on top
        xx = x
        for i, t in enumerate(ws):
            if (i == act) == bool(pas):
                ff = font(int(sz * (pop if i == act else 1))); c = (xx + tw[i] / 2, CY)
                ds.text((c[0] + 4, c[1] + 10), t, font=ff, anchor='mm', fill=(0, 0, 0, 190), stroke_width=13, stroke_fill=(0, 0, 0, 190))
                d.text(c, t, font=ff, anchor='mm', fill=(255, 221, 40, 255) if i == act else (255, 255, 255, 255), stroke_width=12, stroke_fill=(8, 6, 12, 255))
            xx += tw[i] + gap
    sh = sh.filter(ImageFilter.GaussianBlur(7)); sh.alpha_composite(L); return sh
cache = {}
for fn in sorted(x for x in os.listdir(src) if x.endswith('.jpg')):
    f = int(fn[1:5]); im = Image.open(f'{src}/{fn}').convert('RGBA').resize((1080, 1920), Image.LANCZOS)
    for k, g in enumerate(G):
        a = round(g[0][1] * 30) - 1; b = round(G[k + 1][0][1] * 30) - 1 if k + 1 < len(G) else round(g[-1][2] * 30) + 8
        if a <= f < min(b, round(g[-1][2] * 30) + 12):
            act = max(i for i, w in enumerate(g) if i == 0 or round(w[1] * 30) - 1 <= f); age = f - (round(g[act][1] * 30) - 1)
            key = (k, act, min(age, 4))
            if key not in cache: cache[key] = card(g, act, [1.0, 1.12, 1.16, 1.11, 1.07][key[2]])
            im.alpha_composite(cache[key]); break
    im.convert('RGB').save(f'{dst}/{fn}', quality=95)
print(len(G), 'subtitle groups')
