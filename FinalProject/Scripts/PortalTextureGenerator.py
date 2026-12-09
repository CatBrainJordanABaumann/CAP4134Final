import numpy as np
from PIL import Image, ImageFilter

SIZE = 1024
ARMS = 4
TWIST = 6.0
SHARPNESS = 2.0
BACKGROUND = (60, 10, 110)
SWIRL = (215, 160, 255)
OUT_FILE = "purple_swirl.png"

coords = np.linspace(-1, 1, SIZE)
x, y = np.meshgrid(coords, coords)

r = np.sqrt(x**2 + y**2)
theta = np.arctan2(y, x)

wave = np.sin(ARMS * theta + TWIST * np.log(r + 0.05))
brightness = (0.5 + 0.5 * wave) ** SHARPNESS
brightness += np.exp(-(r / 0.15) ** 2)
brightness *= np.clip(1.1 - r, 0, 1)
brightness = np.clip(brightness, 0, 1)

bg = np.array(BACKGROUND, dtype=float)
sw = np.array(SWIRL, dtype=float)
color = bg + (sw - bg) * brightness[..., None]

img = Image.fromarray(color.astype(np.uint8), "RGB")
img = img.filter(ImageFilter.GaussianBlur(3))
img.save(OUT_FILE)
print("Saved", OUT_FILE)