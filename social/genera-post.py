#!/usr/bin/env python3
"""Immagini dei post social di Treart Evolution, nello stile approvato a novembre 2026
(sfondo carta, logo in alto a sinistra, occhiello verde, titolo antracite con parte verde,
punti con spunta, didascalia e sito in basso, grande «e» verde chiaro in basso a destra).

Uso: python3 social/genera-post.py social/post-dicembre-2026.json
Il JSON è un elenco di immagini: {"file": "nome.png", "formato": "1200x1200" | "1200x900",
"occhiello": "...", "titolo": "riga uno\\n*parte verde*", "punti": ["..."], "didascalia": "..."}.
Nel titolo il testo tra asterischi è verde. Le immagini finiscono in public/social/.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, 'sorgente', 'kit')
OUT = os.path.join(ROOT, 'public', 'social')

CARTA = (245, 246, 242)
ANTRACITE = (43, 43, 45)
VERDE_SCURO = (90, 119, 34)
VERDE = (179, 214, 112)
VERDE_CHIARO = (230, 237, 214)
SPUNTA_FONDO = (220, 233, 194)

F_BOLD = os.path.join(KIT, '03-caratteri', 'OpenSans-Bold.ttf')
F_SEMI = os.path.join(KIT, '03-caratteri', 'OpenSans-SemiBold.ttf')
F_GELASIO = os.path.join(KIT, '03-caratteri', 'Gelasio-Bold.ttf')
LOGO = os.path.join(KIT, '01-logo', 'png', 'logo-treart-evolution-colori-2400px.png')


def font(path, size):
    return ImageFont.truetype(path, size)


def spaziato(draw, xy, testo, fnt, fill, spazio):
    """Scrive un testo con spaziatura tra le lettere (per l'occhiello)."""
    x, y = xy
    for ch in testo:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + spazio


def disegna(spec):
    larg, alt = (int(v) for v in spec.get('formato', '1200x1200').split('x'))
    im = Image.new('RGB', (larg, alt), CARTA)
    d = ImageDraw.Draw(im)
    marg = 96

    # grande «e» verde chiaro in basso a destra, tagliata dal bordo
    e_font = font(F_GELASIO, int(alt * 0.62))
    e_layer = Image.new('RGBA', (larg, alt), (0, 0, 0, 0))
    ImageDraw.Draw(e_layer).text((larg - int(larg * 0.37), alt - int(alt * 0.54)), 'e', font=e_font, fill=VERDE_CHIARO + (255,))
    im.paste(e_layer, (0, 0), e_layer)
    d = ImageDraw.Draw(im)

    # logo
    logo = Image.open(LOGO).convert('RGBA')
    logo = logo.crop(logo.getbbox())
    lw = 330
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.paste(logo, (marg, 88), logo)

    y = 88 + logo.height + 90
    # occhiello
    spaziato(d, (marg, y), spec['occhiello'].upper(), font(F_BOLD, 26), VERDE_SCURO, 5)
    y += 50

    # titolo: righe separate da \n, parte tra * verde
    t_font = font(F_BOLD, spec.get('titolo_px', 92))
    for riga in spec['titolo'].split('\n'):
        x = marg
        verde = False
        for pezzo in riga.split('*'):
            if pezzo:
                d.text((x, y), pezzo, font=t_font, fill=VERDE_SCURO if verde else ANTRACITE)
                x += d.textlength(pezzo, font=t_font)
            verde = not verde
        y += int(t_font.size * 1.12)
    y += 54

    # punti con spunta
    p_font = font(F_SEMI, spec.get('punti_px', 36))
    for punto in spec.get('punti', []):
        cx, cy = marg + 16, y + 22
        d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=SPUNTA_FONDO)
        d.line([(cx - 7, cy), (cx - 2, cy + 5), (cx + 8, cy - 6)], fill=VERDE_SCURO, width=4)
        d.text((marg + 56, y), punto, font=p_font, fill=ANTRACITE)
        y += int(p_font.size * 1.95)

    # piè di pagina
    f_font = font(F_BOLD, 30)
    d.text((marg, alt - marg - 36), spec.get('didascalia', ''), font=f_font, fill=VERDE_SCURO)
    sito = 'treart-evolution.com'
    s_font = font(F_SEMI, 30)
    d.text((larg - marg - d.textlength(sito, font=s_font), alt - marg - 36), sito, font=s_font, fill=ANTRACITE)
    return im


def main():
    with open(sys.argv[1], encoding='utf-8') as f:
        specs = json.load(f)
    for spec in specs:
        im = disegna(spec)
        dest = os.path.join(OUT, spec['file'])
        im.save(dest, optimize=True)
        print(f'{spec["file"]}: {im.size[0]}x{im.size[1]}')


if __name__ == '__main__':
    main()
