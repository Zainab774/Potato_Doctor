import matplotlib.pyplot as plt
from PIL import Image
from potato import diagnose
from segmentation import overlay

names = ['Early_blight', 'Late_blight', 'Healthy']
fig, axes = plt.subplots(2, 3, figsize=(12, 8))
for i, name in enumerate(names):
    img = Image.open(f'samples/{name}.jpg')
    r = diagnose(img)
    print(f'\nPhoto: {name}')
    for key, value in r.items():
        print(f'  {key}: {value}')
    axes[0, i].imshow(img)
    axes[0, i].set_title(f"{r['disease']} ({r['confidence']}%)")
    axes[1, i].imshow(overlay(img))
    axes[1, i].set_title(f"Damage {r['damage']}%  {r['severity']}")
for ax in axes.ravel():
    ax.axis('off')
plt.tight_layout()
plt.savefig('demo_output.png', dpi=150)
plt.show()
