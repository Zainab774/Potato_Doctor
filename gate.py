"""Check before diagnosis: does the photo look like the potato training photos?"""
import numpy as np
from PIL import Image
from potato import base_features

def gate_features(img):
    img = img.convert('RGB').resize((128, 128))
    grey = np.array(img.convert('L'), dtype=float)
    gy, gx = np.gradient(grey)
    size, angle = np.hypot(gx, gy), np.arctan2(gy, gx) % np.pi
    shape = []                                   # edge directions in a 4 x 4 grid
    for r in range(4):
        for c in range(4):
            box = (slice(r*32, r*32+32), slice(c*32, c*32+32))
            h = np.histogram(angle[box], bins=6, range=(0, np.pi), weights=size[box])[0]
            shape.extend(h / (h.sum() + 1e-6))
            shape.append(size[box].mean() / 50)
    hsv = np.array(img.convert('HSV'))
    border = np.concatenate([hsv[:10], hsv[-10:], hsv[:, :10].swapaxes(0, 1),
                             hsv[:, -10:].swapaxes(0, 1)]).reshape(-1, 3)   # background
    back = np.concatenate([border.mean(0), border.std(0)]) / 255
    return np.concatenate([base_features(img), shape, back])
