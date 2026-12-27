# Dataset and class-balancing audit

Counts verified from the image folders included in this ZIP:

| Folder | Images | Role |
|---|---:|---|
| `Potato___Early_blight` | 1,000 | Disease classifier |
| `Potato___Late_blight` | 1,000 | Disease classifier |
| `Potato___healthy` | 152 | Disease classifier |
| `Not_potato` | 2,801 | Potato/non-potato gate |

The disease model uses an 80% training / 20% test split with stratification. Therefore the approximate original training counts are 800 Early Blight, 800 Late Blight, and 121 Healthy. The exact split is reproducible with `random_state=42`.

`train.py` augments training images only, balancing the training set to the largest training class. It leaves the test set as original images. This is preferable to copying images before splitting, which can cause leakage between training and test sets.

## What remains to improve

1. Add more genuine Healthy potato-leaf photographs from a reliable, documented source.
2. Check for duplicate or near-duplicate images across the dataset before claiming independent test performance.
3. Validate segmentation masks against manually annotated leaf/disease masks on a separate sample.
4. Report per-class precision, recall and F1-score, plus a confusion matrix—not only overall accuracy.

**No synthetic or duplicated files have been added to the dataset in this submission.**
