# SolarSightAI

Web app that classifies electroluminescence (EL) images of solar cells as healthy or potentially defective, with Grad-CAM explanations, inspection history and PDF reports.

**Live demo:** https://solarsightai.onrender.com (first load can take about a minute)

**Tech:** Python, PyTorch, FastAPI, SQLite, React (Vite)
![SolarSightAI demo](docs/demo.png)

## Results (test set, 394 images)

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| Custom CNN | 0.802 | 0.735 | 0.581 | 0.649 | 0.840 |
| EfficientNet-B0 | 0.871 | 0.854 | 0.710 | 0.775 | 0.926 |

## Run it
1. Download the dataset into `data/raw/elpv-dataset/`.
2. `py -3.11 -m venv venv`, then `venv\Scripts\Activate.ps1`
3. Install PyTorch and torchvision from pytorch.org, then `python -m pip install -r requirements.txt`
4. Backend: `python -m uvicorn src.api:app --reload`
5. Frontend: `cd frontend`, `npm install`, `npm run dev`

## Limitations
- Misses some defective cells (36 of 124 in the test set).
- Random split, not split by module, so scores may be optimistic.
- Works only on single-cell EL images. Grad-CAM is not exact defect localization.

## Dataset
[ELPV dataset](https://github.com/zae-bayern/elpv-dataset) by Buerhop-Lutz, Deitsch et al., licensed CC BY-NC-SA 4.0. Non-commercial academic use.

## Try it
Upload any image from the `samples/` folder. They come from the [ELPV dataset](https://github.com/zae-bayern/elpv-dataset) (CC BY-NC-SA 4.0).