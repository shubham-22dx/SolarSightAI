from pathlib import Path
import cv2
import numpy as np
import onnxruntime as ort

ROOT = Path(__file__).resolve().parent.parent
session = ort.InferenceSession(str(ROOT / "models" / "solarsight.onnx"), providers=["CPUExecutionProvider"])

mean = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(1, 3, 1, 1)
std = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(1, 3, 1, 1)

def predict(gray):
    img = cv2.resize(gray, (224, 224))
    x = np.repeat((img.astype(np.float32) / 255.0)[None, None], 3, axis=1)
    logit, cam = session.run(None, {"x": (x - mean) / std})

    cam = cam[0]
    cam = cv2.resize(cam / (cam.max() + 1e-8), (224, 224))
    heat = cv2.applyColorMap((cam * 255).astype("uint8"), cv2.COLORMAP_JET)
    overlay = cv2.addWeighted(cv2.cvtColor(img, cv2.COLOR_GRAY2BGR), 0.6, heat, 0.4, 0)

    return float(1 / (1 + np.exp(-logit[0, 0]))), overlay