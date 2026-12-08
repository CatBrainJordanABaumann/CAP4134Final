import math
import random
from tkinter.ttk import Scale
from PIL import Image, ImageDraw, ImageFilter

FPS = 24
SECONDS = 2
SIZE = 1024
SCALE = 4
BLUR = 14
BASE_RADIUS = 0.4
OUT_FOLDER = r"[path]"
SEED = 1

frames = FPS * SECONDS
random.seed(SEED)

waves = []
for i in range(6):
    freq = random.randint(3,14)
    amp = random.uniform(0.005, 0.025)
    phase = random.uniform(0, 2 * math.pi)
    speed = random.choice([-2,-1,1,2])
    waves.append((freq, amp, phase, speed))

big = SIZE * SCALE
center = big / 2

for frame in range(frames):
    t = frame / frames

    points = []
    steps = 2000
    for s in range(steps):
        angle = s / steps * 2 * math.pi
        radius = BASE_RADIUS
        for freq, amp, phase, speed in waves:
            radius += math.sin(angle * freq + phase + t * speed * 2 * math.pi) * amp
        x = center + math.cos(angle) * radius * big
        y = center + math.sin(angle) * radius * big
        points.append((x, y))

    img = Image.new("RGB", (big, big), (0, 0, 0))
    ImageDraw.Draw(img).polygon(points, fill=(255, 255, 255))
    img = img.resize((SIZE, SIZE), Image.LANCZOS)
    img = img.filter(ImageFilter.GaussianBlur(BLUR))
    img.save(f"{OUT_FOLDER}/halo.{frame + 1}.png")

print(f"Saved {frames} images")