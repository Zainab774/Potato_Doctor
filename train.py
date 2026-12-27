import glob, json, shutil
import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image, ImageFilter, ImageEnhance
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, recall_score, ConfusionMatrixDisplay
from potato import base_features, new_features, augment, damage_percent

folders = {'Early blight': 'Potato___Early_blight', 'Late blight': 'Potato___Late_blight',
           'Healthy': 'Potato___healthy'}
paths, labels = [], []
for name, folder in folders.items():
    for p in sorted(glob.glob(f'dataset/{folder}/*')):
        paths.append(p)
        labels.append(name)
# Split FIRST, so that copies of a test photo can never be in training
p_train, p_test, y_train, y_test = train_test_split(
    paths, labels, test_size=0.2, random_state=42, stratify=labels)
train_imgs = [Image.open(p).convert('RGB') for p in p_train]
test_imgs = [Image.open(p).convert('RGB') for p in p_test]
rng = np.random.default_rng(42)

# Class balancing: add changed copies until every class has the same number
target = max(y_train.count(c) for c in folders)
bal_imgs, bal_y = list(train_imgs), list(y_train)
for c in folders:
    own = [i for i, l in zip(train_imgs, y_train) if l == c]
    print(f'{c}: {len(own)} real training photos + {target - len(own)} copies = {target}')
    for k in range(target - len(own)):
        bal_imgs.append(augment(own[k % len(own)], rng))
        bal_y.append(c)

tests = {'Normal': test_imgs,
         'Dim': [ImageEnhance.Brightness(i).enhance(0.6) for i in test_imgs],
         'Blurry': [i.filter(ImageFilter.GaussianBlur(1.5)) for i in test_imgs]}

cache = {}
def numbers(extract, img):          # remember results so each photo is processed once
    key = (extract.__name__, id(img))
    if key not in cache:
        cache[key] = extract(img)
    return cache[key]

def run(extract, imgs, y):
    model = RandomForestClassifier(n_estimators=150, min_samples_leaf=2, random_state=42,
                                   class_weight='balanced')
    model.fit([numbers(extract, i) for i in imgs], y)
    preds = [model.predict([numbers(extract, i) for i in t]) for t in tests.values()]
    scores = [accuracy_score(y_test, p) * 100 for p in preds]
    scores.append(recall_score(y_test, preds[0], labels=['Healthy'], average=None)[0] * 100)
    return model, scores

_, s1 = run(base_features, train_imgs, y_train)
_, s2 = run(new_features, train_imgs, y_train)
_, s3 = run(new_features, bal_imgs, bal_y)
robust = bal_imgs + [augment(i, rng) for i in bal_imgs]
final, s4 = run(new_features, robust, bal_y * 2)

table = pd.DataFrame([s1, s2, s3, s4], columns=list(tests) + ['Healthy found'],
                     index=['Existing model', '+ segmentation', '+ balancing', '+ robust (final)'])
print('\nTest results (%)\n', table.round(1).to_string())
table.round(1).to_csv('results.csv')
joblib.dump({'model': final}, 'model.joblib', compress=3)

table[list(tests)].T.plot(kind='bar', rot=0, figsize=(9, 5), ylim=(0, 115), ylabel='Accuracy %')
plt.legend(loc='upper center', ncol=2)
plt.tight_layout()
plt.savefig('comparison.png', dpi=150)

X = [numbers(new_features, i) for i in test_imgs]
pred, probs = final.predict(X), final.predict_proba(X).max(axis=1)
ConfusionMatrixDisplay.from_predictions(y_test, pred)
plt.tight_layout()
plt.savefig('confusion_matrix.png', dpi=150)
sure = probs >= 0.70
print(f'\nConfident answers: {sure.sum()} of {len(sure)}, accuracy '
      f'{accuracy_score(np.array(y_test)[sure], pred[sure]):.1%}')
for name in folders:
    d = [damage_percent(i) for i, l in zip(test_imgs, y_test) if l == name]
    print(f'Average damage for {name}: {np.mean(d):.1f}%')
for name in folders:
    shutil.copy(next(p for p, l in zip(p_test, y_test) if l == name),
                f"samples/{name.replace(' ', '_')}.jpg")
