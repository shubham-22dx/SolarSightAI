from pathlib import Path
import cv2
import torch
import torch.nn as nn
from torchvision import models

ROOT = Path(__file__).resolve().parent.parent
device = "cuda" if torch.cuda.is_available() else "cpu"

model = models.efficientnet_b0()
model.classifier[1] = nn.Linear(model.classifier[1].in_features, 1)
model.load_state_dict(torch.load(ROOT / "models" / "efficientnet_best.pt", map_location=device))
model.to(device).eval()

mean = torch.tensor([0.485, 0.456, 0.406], device=device).view(1, 3, 1, 1)
std = torch.tensor([0.229, 0.224, 0.225], device=device).view(1, 3, 1, 1)

def predict(gray):
    img = cv2.resize(gray, (224, 224))
    x = torch.tensor(img / 255.0, dtype=torch.float32, device=device)
    x = (x.repeat(1, 3, 1, 1) - mean) / std

    feats = model.features(x)
    feats.retain_grad()
    out = model.classifier(torch.flatten(model.avgpool(feats), 1))
    model.zero_grad()
    out.sum().backward()

    weights = feats.grad.mean(dim=(2, 3), keepdim=True)
    cam = torch.relu((weights * feats).sum(dim=1))[0].detach().cpu().numpy()
    cam = cv2.resize(cam / (cam.max() + 1e-8), (224, 224))
    heat = cv2.applyColorMap((cam * 255).astype("uint8"), cv2.COLORMAP_JET)
    overlay = cv2.addWeighted(cv2.cvtColor(img, cv2.COLOR_GRAY2BGR), 0.6, heat, 0.4, 0)

    return torch.sigmoid(out).item(), overlay