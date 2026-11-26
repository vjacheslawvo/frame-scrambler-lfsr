"""
Демонстрація на серії кадрів ("відео" з дрона).

Генерую просту карту місцевості (поля, дорога, річка, будинки) і "пролітаю"
над нею вікном камери, по дорозі їде машина. Кожен кадр шифрується тим самим
ключем, як у статті, потім дешифрується. На виході:
  out/frames/orig_XX.png, enc_XX.png, dec_XX.png
  out/demo.gif  - три кадри поруч: оригінал | зашифрований | розшифрований
"""
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from scrambler import correlation, decrypt, encrypt

KEY = 44257
COLS, ROWS = 4, 3
FRAME_W, FRAME_H = 480, 360
N_FRAMES = 24
OUT = "out"


def make_map(w=1400, h=900, seed=7) -> Image.Image:
    rnd = random.Random(seed)
    im = Image.new("RGB", (w, h), (96, 140, 70))
    d = ImageDraw.Draw(im)
    # поля
    for _ in range(60):
        x, y = rnd.randrange(w), rnd.randrange(h)
        fw, fh = rnd.randint(80, 220), rnd.randint(60, 160)
        col = rnd.choice([(170, 160, 80), (120, 160, 60), (150, 120, 70), (80, 120, 50)])
        d.rectangle([x, y, x + fw, y + fh], fill=col, outline=(70, 90, 50))
    # річка
    pts = [(x, int(650 + 80 * np.sin(x / 140))) for x in range(0, w + 20, 20)]
    d.line(pts, fill=(60, 110, 180), width=38)
    # дорога (горизонтальна) і поперечна
    d.rectangle([0, 300, w, 340], fill=(90, 90, 90))
    for x in range(0, w, 50):
        d.rectangle([x, 318, x + 25, 322], fill=(230, 230, 230))
    d.rectangle([700, 0, 735, h], fill=(90, 90, 90))
    # будинки вздовж дороги
    for x in range(30, w, 90):
        for y in (230, 360):
            if rnd.random() < 0.7 and not (660 < x < 760):
                d.rectangle([x, y, x + 50, y + 50], fill=(180, 70, 60), outline=(60, 30, 30), width=3)
    # дерева
    for _ in range(250):
        x, y = rnd.randrange(w), rnd.randrange(h)
        r = rnd.randint(6, 14)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(40, 90, 40))
    return im


def make_frames():
    world = make_map()
    frames = []
    for i in range(N_FRAMES):
        t = i / (N_FRAMES - 1)
        cam_x = int(50 + t * 800)  # дрон летить вздовж дороги
        cam_y = 100
        car_x = int(150 + t * 1050)
        scene = world.copy()
        d = ImageDraw.Draw(scene)
        d.rectangle([car_x, 304, car_x + 48, 316], fill=(250, 220, 30), outline=(0, 0, 0), width=2)
        frame = scene.crop((cam_x, cam_y, cam_x + FRAME_W, cam_y + FRAME_H))
        d2 = ImageDraw.Draw(frame)
        d2.text((8, 8), f"CAM-1  frame {i:02d}", fill=(255, 255, 255))
        frames.append(np.array(frame))
    return frames


def label(img: np.ndarray, text: str) -> Image.Image:
    im = Image.fromarray(img)
    canvas = Image.new("RGB", (im.width, im.height + 24), (20, 20, 20))
    canvas.paste(im, (0, 24))
    ImageDraw.Draw(canvas).text((6, 5), text, fill=(255, 255, 255), font=ImageFont.load_default())
    return canvas


def main():
    os.makedirs(f"{OUT}/frames", exist_ok=True)
    gif = []
    corr_enc, corr_dec = [], []
    for i, frame in enumerate(make_frames()):
        enc = encrypt(frame, KEY, COLS, ROWS)
        dec = decrypt(enc, KEY, COLS, ROWS)
        assert np.array_equal(dec, frame), "дешифрування дало інший кадр!"
        for name, im in (("orig", frame), ("enc", enc), ("dec", dec)):
            Image.fromarray(im).save(f"{OUT}/frames/{name}_{i:02d}.png")
        corr_enc.append(correlation(frame, enc))
        corr_dec.append(correlation(frame, dec))

        row = Image.new("RGB", (FRAME_W * 3 + 20, FRAME_H + 24), (20, 20, 20))
        row.paste(label(frame, "Original"), (0, 0))
        row.paste(label(enc, f"Encrypted (key={KEY}, {COLS}x{ROWS})"), (FRAME_W + 10, 0))
        row.paste(label(dec, "Decrypted"), (2 * FRAME_W + 20, 0))
        gif.append(row)

    gif[0].save(f"{OUT}/demo.gif", save_all=True, append_images=gif[1:], duration=150, loop=0)
    gif[N_FRAMES // 2].save(f"{OUT}/demo_frame.png")
    print(f"Кадрів: {N_FRAMES}, ключ {KEY}, сітка {COLS}x{ROWS}")
    print(f"Середня |кореляція| оригінал/шифр:    {np.mean(np.abs(corr_enc)) * 100:.2f}%")
    print(f"Середня кореляція оригінал/дешифр:   {np.mean(corr_dec) * 100:.2f}%")
    print(f"Результат: {OUT}/demo.gif, {OUT}/frames/")


if __name__ == "__main__":
    main()
