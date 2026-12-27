import glob
import joblib
import numpy as np
from PIL import Image
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.model_selection import train_test_split
from potato import augment
from gate import gate_features

potato, disease = [], []
for folder in ['Potato___Early_blight', 'Potato___Late_blight', 'Potato___healthy']:
    for p in sorted(glob.glob(f'dataset/{folder}/*')):
        potato.append(p)
        disease.append(folder)
p_train, p_test = train_test_split(potato, test_size=0.2, random_state=42, stratify=disease)

# Some plants are kept out of training, to test on leaves the check has never seen
UNSEEN = ['Soybean', 'Soyabean', 'Apple', 'Squash', 'Raspberry']
others = sorted(glob.glob('dataset/Not_potato/*'))
unseen = [p for p in others if any(u.lower() in p.lower() for u in UNSEEN)]
o_train, o_test = train_test_split([p for p in others if p not in unseen],
                                   test_size=0.2, random_state=42)

rng = np.random.default_rng(42)
def load(paths, copies=False):
    X = []
    for p in paths:
        img = Image.open(p).convert('RGB')
        X.append(gate_features(img))
        if copies:
            X.append(gate_features(augment(img, rng)))
    return np.array(X)

X = np.vstack([load(p_train, True), load(o_train, True)])
y = [1] * (2 * len(p_train)) + [0] * (2 * len(o_train))
model = ExtraTreesClassifier(n_estimators=200, min_samples_leaf=2, random_state=42,
                             class_weight='balanced')
model.fit(X, y)

LIMIT = 0.5
def accepted(paths):
    return (model.predict_proba(load(paths))[:, 1] >= LIMIT).mean() * 100

print(f'Potato leaves accepted: {accepted(p_test):.1f}% of {len(p_test)}')
print(f'Other leaves rejected (known plants): {100 - accepted(o_test):.1f}% of {len(o_test)}')
print(f'Other leaves rejected (unseen plants): {100 - accepted(unseen):.1f}% of {len(unseen)}')
joblib.dump({'model': model, 'limit': LIMIT}, 'gate.joblib', compress=3)
