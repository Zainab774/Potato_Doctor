"""Image segmentation: find the leaf, then the diseased region inside it."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

def otsu(x):
    h = np.bincount(x.ravel(), minlength=256).astype(float)
    p = h / h.sum()
    w = np.cumsum(p)
    m = np.cumsum(p * np.arange(256))
    between = (m[-1] * w - m) ** 2 / (w * (1 - w) + 1e-12)
    return int(between.argmax())

def segment(img):
    """Return two True/False masks: leaf pixels and diseased pixels."""
    hsv = np.array(img.convert('RGB').resize((256, 256)).convert('HSV')).astype(int)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    # Step 1: leaf = pixels where green is stronger than blue (the background is grey-blue).
    # The threshold is chosen automatically by the Otsu method.
    rgb = np.array(img.convert("RGB").resize((256, 256))).astype(int)
    x = np.clip(rgb[..., 1] - rgb[..., 2] + 100, 0, 255).astype(np.uint8)
    leaf = ndi.binary_opening(x > otsu(x), iterations=2)
    leaf = ndi.binary_closing(np.pad(leaf, 10), iterations=4)[10:-10, 10:-10]
    parts, n = ndi.label(leaf)
    if n:                                           # keep only the biggest object
        leaf = parts == np.bincount(parts.ravel())[1:].argmax() + 1
    leaf = ndi.binary_fill_holes(leaf)
    # Step 2: grey dead patches are not green. Recover those that sit in notches of the
    # leaf and look different from the background colour (taken from the photo border)
    a = np.array(img.convert("RGB").resize((256, 256))).astype(float)
    border = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3),
                             a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)])
    differs = np.linalg.norm(a - np.median(border, 0), axis=2) > 30
    # close the notches: grow the leaf by 18 pixels, then shrink it back (fast version)
    grown = ndi.distance_transform_edt(~np.pad(leaf, 30)) <= 18
    hull = (ndi.distance_transform_edt(grown) > 18)[30:-30, 30:-30] | leaf
    leaf = ndi.binary_fill_holes(leaf | ndi.binary_opening(hull & differs, iterations=2))
    parts, n = ndi.label(leaf)
    if n:
        leaf = parts == np.bincount(parts.ravel())[1:].argmax() + 1
    # Step 3: diseased = grey or brown (not green) pixels inside the leaf
    inside = ndi.binary_erosion(leaf, iterations=3)  # ignore the shadowed edge
    soft = ndi.gaussian_filter(a, (1, 1, 0))
    R, G, B = soft[..., 0], soft[..., 1], soft[..., 2]
    greenness = (2 * G - R - B) / (R + G + B + 1)
    spots = inside & ((greenness < 0.05) | (R > G * 0.99))     # not green = diseased
    spots = ndi.binary_opening(spots, iterations=2)            # remove small noisy dots
    return leaf, spots

def damage_percent(img):
    leaf, spots = segment(img)
    return float(100 * spots.sum() / max(leaf.sum(), 1))

def overlay(img):
    """Picture for the demo: background faded, diseased region shown in red."""
    leaf, spots = segment(img)
    a = np.array(img.convert('RGB').resize((256, 256))).astype(float)
    a[~leaf] = a[~leaf] * 0.25 + 190
    a[spots] = a[spots] * 0.35 + np.array([255, 0, 0]) * 0.65
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
