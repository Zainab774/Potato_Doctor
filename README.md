# Potato Doctor — Potato Leaf Disease Detection

A student project that classifies potato-leaf images as **Early Blight**, **Late Blight**, or **Healthy**, checks whether an image appears to contain a potato leaf, and displays a rule-based leaf/disease-region overlay with an estimated damaged-area percentage.

## 1. Current evaluation results

The final disease classifier's confusion matrix contains 431 held-out images:

| Actual class | Correct predictions | Incorrect predictions | Recall |
|---|---:|---:|---:|
| Early Blight | 198 / 200 | 2 | 99.00% |
| Healthy | 31 / 31 | 0 | 100.00% |
| Late Blight | 195 / 200 | 5 | 97.50% |
| **Total** | **424 / 431** | **7** | **98.38% accuracy** |

The overall accuracy is calculated as `424 / 431 × 100 = 98.38%`.

The `results.csv` robustness comparison reports the following condition-specific results for the **Robust (Final)** model:

| Image condition | Reported result |
|---|---:|
| Normal | 98.4% |
| Dim | 96.1% |
| Blurry | 96.3% |
| Healthy found | 100.0% |

These condition-specific figures are reported separately from the 431-image confusion matrix. They should not be described as the same metric or combined into one accuracy score. The confusion matrix evaluates the three potato disease classes; it does not measure the separate Not-potato gate.

The application was also manually smoke-tested with one example from each of these categories: Early Blight, Late Blight, Healthy potato leaf, and a tomato/non-potato leaf. These checks demonstrate basic application flow only; four examples are not a statistically meaningful performance evaluation.

## 2. Dataset audit

The included dataset currently contains:

| Class | Original images |
|---|---:|
| Potato Early Blight | 1,000 |
| Potato Late Blight | 1,000 |
| Potato Healthy | 152 |
| Not-potato images (gate dataset) | 2,801 |

**Important:** the disease-training script splits original images into training and test sets first, then balances the training set with augmented copies. With an 80/20 split, the Healthy training subset is approximately 121 original photos; the other balanced examples are altered copies, not new real photographs. The confusion matrix contains 31 Healthy test images, so its 100% Healthy recall should be interpreted cautiously.

See `DATASET_AUDIT.md` for further dataset notes.

## 3. Requirements

- Windows 10/11
- Python 3.12 (recommended; dependencies are pinned in `requirements.txt`)
- Internet connection for the first dependency installation

## 4. Run on Windows

The submission includes the trained `model.joblib` disease classifier and `gate.joblib` potato/non-potato gate. You do not need to retrain the models just to run the application.

Open Command Prompt or PowerShell in this folder and run:

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Run the web application with the included trained models:

```bat
python -m streamlit run app.py
```

Choose **Upload an image** to select a JPG/PNG file, or **Take a photo** to use a camera supported by your browser. Allow camera permission when prompted. Camera access may require localhost or an HTTPS connection.

If you intentionally want to retrain the disease classifier, run `python train.py`. It creates/overwrites `model.joblib`, `results.csv`, `comparison.png`, and `confusion_matrix.png`; keep a backup of the included trained model first. Training may take several minutes or longer depending on CPU speed.

## 5. Project files

- `app.py` — Streamlit upload and camera-capture interface
- `model.joblib` — trained three-class disease classifier (required by the app)
- `potato.py` — image features, augmentation, diagnosis and advice
- `segmentation.py` — rule-based leaf and suspected diseased-region masks, damage estimate and overlay
- `train.py` — train/test split, class balancing, robustness comparison and final disease model
- `gate.py`, `gate.joblib` — potato-leaf gate
- `train_gate.py` — script to retrain the gate (not normally needed)
- `demo.py` — sample-image demonstration
- `dataset/` — source images
- `samples/` — demonstration images
- `results.csv` — reported robustness comparison
- `comparison.png` — comparison graph
- `confusion_matrix.png` — three-class disease confusion matrix
- `VIVA.md` — viva preparation
- `Potato_Doctor_Presentation.pptx` — presentation

## 6. What the improvements do

### Class balancing

The script first splits original images into training and test sets. It then augments only the training images until each class has the same number of training examples. This reduces class-count imbalance during fitting and avoids putting augmented copies of a training image into the test set. It does **not** replace collecting more genuine Healthy images.

### Robustness comparison

The generated `results.csv` compares the reported model variants under normal, dim and blurry image conditions and reports a Healthy-found value. These are the script's reported evaluation outputs. Consult the training code when explaining the exact evaluation procedure in a viva.

### Segmentation and damage estimate

`segmentation.py` estimates the leaf mask and suspected grey/brown regions using image-processing rules. Damage percentage is calculated as:

`(suspected diseased pixels inside the leaf / detected leaf pixels) × 100`

This is a heuristic estimate, not a validated agronomic measurement or a learned semantic-segmentation model. Lighting, background, leaf colour and image quality can affect it. The displayed damage percentage should not be treated as a definitive disease-severity measurement.

## 7. Limitations and responsible interpretation

- The Healthy class has substantially fewer original images than the disease classes.
- Augmentation increases training examples but not the diversity of real Healthy leaves.
- The confusion matrix contains 431 images and only three disease classes; it does not evaluate the Not-potato gate.
- The Healthy test subset contains 31 images. Its 100% recall does not establish perfect performance on all healthy leaves.
- The segmentation is rule-based; its overlay indicates suspected regions and can include false positives or miss disease.
- The classifier is trained on the included dataset domain. Results on real field photos, different cameras, backgrounds or potato varieties may differ.
- Confidence is a model score, not a guarantee. Seek advice from an agriculture specialist before making crop-treatment decisions.

Do not present the reported results as a guarantee of real-world performance. Keep the confusion matrix, `results.csv`, and the dataset limitations with the project submission.
