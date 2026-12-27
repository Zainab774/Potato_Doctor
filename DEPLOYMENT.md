# Potato Doctor — Deployment Guide

## 1. System requirements

- Windows 10 or Windows 11
- Python 3.12 recommended
- Internet access for installing Python packages the first time
- A modern browser such as Chrome or Edge
- A camera is optional; image upload works without one

## 2. Extract the submission

1. Download `Potato_Doctor_Final_Submission.zip`.
2. Right-click the ZIP file and choose **Extract All**.
3. Open the extracted `Potato_Doctor` folder.
4. Confirm that `app.py`, `potato.py`, `segmentation.py`, `model.joblib`, `gate.joblib`, and `requirements.txt` are present in that folder.

Do not move the model files away from `app.py`. The application loads them from the project directory.

## 3. Create an isolated Python environment

Open PowerShell in the `Potato_Doctor` folder. Run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks environment activation, use Command Prompt instead:

```bat
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The provided `requirements.txt` pins scikit-learn to 1.5.1. Keep the pinned dependency versions when loading the included serialized model; do not casually upgrade scikit-learn independently.

## 4. Start the application

From the same folder, with the virtual environment active, run:

```powershell
python -m streamlit run app.py
```

Streamlit will print a local address, usually `http://localhost:8501`. Open that address in Chrome or Edge.

## 5. Use the application

- Select **Upload an image** to choose a JPG, JPEG, or PNG image.
- Select **Take a photo** to capture an image through a browser-supported camera.
- When using the camera, allow the browser's camera permission prompt.
- The application displays the predicted category, model confidence, a heuristic damage estimate, severity label, advice, and a segmentation overlay for potato-leaf predictions.

Camera access is generally supported on `localhost` or on an HTTPS website. A camera may be unavailable if another application is using it, browser permission is denied, or Windows camera privacy settings block browser access. Image upload remains available as an alternative.

## 6. Troubleshooting

### `model.joblib` or `gate.joblib` not found

Make sure both files are in the same `Potato_Doctor` folder as `app.py`. Extract the complete ZIP rather than copying `app.py` by itself.

### Package installation or model-loading error

Activate the project's virtual environment and reinstall the pinned packages:

```powershell
python -m pip install -r requirements.txt
```

Use the Python interpreter from that same environment to launch Streamlit.

### Camera does not open

Allow camera permission for the local Streamlit page, check Windows **Settings > Privacy & security > Camera**, close other apps using the camera, and refresh the page. Use image upload if camera access is unavailable.

### Port 8501 is already in use

Run Streamlit on another port:

```powershell
python -m streamlit run app.py --server.port 8502
```

Then open `http://localhost:8502`.

## 7. Model and evaluation notes

The included `model.joblib` and `gate.joblib` are already trained. Retraining is not required for normal use. If intentionally retraining, review `README.md` first and keep a backup of the included model files.

The reported 98.38% accuracy refers to the 431-image held-out evaluation for the three potato classes only. It is not a guarantee of real-world accuracy and does not evaluate the separate non-potato gate. The displayed damage percentage is a rule-based estimate, not a validated agricultural measurement.
