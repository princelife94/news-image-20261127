"""Recompose the 27 Nov 2026 newspaper from six AI-generated panels:
lead story full-width, five smaller panels, verified factual subheads.
Deterministic: same input -> same output bytes."""
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

BASE = '/home/hatch/workspace/makefun/news-image-20261127'
OUT = BASE + '/entry.png'
NAVY = (26, 38, 68)
GRAY = (52, 60, 76)

SERIF_B = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
SANS_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def font(path, size):
    return ImageFont.truetype(path, size)


def fit_font(draw, text, path, max_size, width):
    size = max_size
    while size > 10:
        f = font(path, size)
        if draw.textlength(text, font=f) <= width:
            return f
        size -= 1
    return font(path, 10)


def cover_crop(im, w, h, focus_y=0.5):
    """Center-crop to aspect then resize (deterministic).
    focus_y 0..1 shifts the crop window toward the top/bottom."""
    iw, ih = im.size
    s = max(w / iw, h / ih)
    nw, nh = round(iw * s), round(ih * s)
    im2 = im.resize((nw, nh), Image.LANCZOS)
    x = (nw - w) // 2
    y = round((nh - h) * focus_y)
    return im2.crop((x, y, x + w, y + h))


panels = {
    'kyiv':   Image.open(BASE + '/panels/kyiv.png').convert('RGB'),
    'kuwait': Image.open(BASE + '/panels/kuwait-v2.png').convert('RGB'),
    'storm':  Image.open(BASE + '/panels/storm-v2.png').convert('RGB'),
    'eu':     Image.open(BASE + '/panels/eu.png').convert('RGB'),
    'nz':     Image.open(BASE + '/panels/nz.png').convert('RGB'),
    'niger':  ImageEnhance.Contrast(ImageEnhance.Color(Image.open(BASE + '/panels/niger.png').convert('RGB')).enhance(1.18)).enhance(1.12),
}

W = 1024
page = Image.new('RGB', (W, 1024), 'white')
d = ImageDraw.Draw(page)

# masthead
d.text((W // 2, 52), 'THE WORLD', font=font(SERIF_B, 62), fill=NAVY, anchor='mm')
d.text((W // 2, 96), '27 NOVEMBER 2026', font=font(SANS, 24), fill=NAVY, anchor='mm')
d.line([56, 116, 968, 116], fill=NAVY, width=2)


def headline_block(y, text, sub, width, cx, max_h=34):
    f = fit_font(d, text, SANS_B, max_h, width)
    d.text((cx, y), text, font=f, fill=NAVY, anchor='ma')
    fh = f.size
    fs = fit_font(d, sub, SANS, 16, width)
    d.text((cx, y + fh + 6), sub, font=fs, fill=GRAY, anchor='ma')
    return y + fh + 6 + fs.size


# lead: Kyiv full width (focus toward the bottom to keep the domes)
page.paste(cover_crop(panels['kyiv'], 912, 258, focus_y=0.8), (56, 128))
headline_block(398, 'KYIV BRACES FOR NEW MASS STRIKE',
               'Zelenskyy warns of Russian barrage; Trump urges Putin to pull back',
               912, W // 2, 34)

# row A: 3 panels
ax = [56, 368, 680]
aw = 288
for i, (key, head, sub) in enumerate([
        ('kuwait', 'IRAN DENIES KUWAIT ATTACK',
         'Tehran denies role; Trump says victory is near'),
        ('storm', 'US STORM BLACKS OUT EAST COAST',
         'Nearly 1m homes dark; 2,000 flights delayed'),
        ('eu', 'EU SPLIT OVER UKRAINE LOAN',
         'No deal on \u20ac45bn after 12 hours of talks')]):
    x = ax[i]
    page.paste(cover_crop(panels[key], aw, 178), (x, 472))
    headline_block(660, head, sub, aw, x + aw // 2, 19)

# row B: 2 panels
bx = [56, 524]
bw = 444
for i, (key, head, sub) in enumerate([
        ('nz', 'NZ COALITION ONE SEAT SHORT',
         'Luxon needs centrist deal to stay in power'),
        ('niger', '13 NIGER SOLDIERS KILLED',
         'National Guard hit near Mali border in Sanam')]):
    x = bx[i]
    page.paste(cover_crop(panels[key], bw, 178), (x, 724))
    headline_block(912, head, sub, bw, x + bw // 2, 24)

# footer
d.text((W // 2, 990), 'Sources: Reuters  \u00b7  Daily Summary Of  \u00b7  10 Things  \u2014  27 November 2026',
       font=font(SANS, 14), fill=GRAY, anchor='mm')

page.save(OUT, 'PNG', optimize=True, compress_level=9)
print('saved', OUT)
