"""Image features, training helpers and prediction."""
import joblib
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

def base_features(img):
    """Existing approach: colour histogram + texture."""
    img = img.convert('RGB').resize((128, 128))
    hsv = np.array(img.convert('HSV')).reshape(-1, 3)
    colour = np.histogramdd(hsv, bins=(12, 4, 4), range=[(0, 256)] * 3)[0].ravel() / len(hsv)
    edges = np.array(img.convert('L').filter(ImageFilter.FIND_EDGES))
    texture = np.histogram(edges, bins=16, range=(0, 256))[0] / edges.size
    return np.concatenate([colour, texture])

# FEATURE 1: damage estimate using image segmentation (see segmentation.py)
from segmentation import segment, damage_percent

def new_features(img):
    return np.append(base_features(img), damage_percent(img) / 100)

# FEATURE 2: train on changed copies so the model copes with poor photos
def augment(img, rng):
    img = img.convert('RGB').rotate(rng.uniform(-30, 30), fillcolor=(128, 128, 128))
    img = ImageEnhance.Brightness(img).enhance(rng.uniform(0.5, 1.4))
    return img.filter(ImageFilter.GaussianBlur(rng.uniform(0, 1.5)))

# FEATURE 3: smart result with "Not sure", severity level and advice
ADVICE = {
    'Early blight': 'Remove badly affected leaves, rotate crops and ask an agriculture officer about fungicide.',
    'Late blight': 'Act quickly. Remove infected plants and contact an agriculture officer.',
    'Healthy': 'No disease seen. Keep checking the plants.',
}

def is_potato(img):
    from gate import gate_features
    g = joblib.load('gate.joblib')
    return g['model'].predict_proba([gate_features(img)])[0][1] >= g['limit']

def diagnose(img, saved=None):
    if not is_potato(img):
        return {'disease': 'Not a potato leaf', 'confidence': '-', 'damage': '-', 'severity': '-',
                'advice': 'Upload one potato leaf on a plain background.'}
    saved = saved or joblib.load('model.joblib')
    probs = saved['model'].predict_proba([new_features(img)])[0]
    name = str(saved['model'].classes_[probs.argmax()])
    confidence = float(probs.max())
    sure = confidence >= 0.70
    damage = damage_percent(img)
    level = 'Mild' if damage < 10 else 'Moderate' if damage < 25 else 'Severe'
    return {'disease': name if sure else 'Not sure',
            'confidence': round(confidence * 100, 1),
            'damage': round(damage, 1),
            'severity': level if sure and name != 'Healthy' else '-',
            'advice': ADVICE[name] if sure else 'Take a clearer photo of one leaf or ask an expert.'}
