import torch
import torch.nn as nn
from torchvision import models

class WithCam(nn.Module):
    def __init__(self, m):
        super().__init__()
        self.m = m

    def forward(self, x):
        f = self.m.features(x)
        out = self.m.classifier(torch.flatten(self.m.avgpool(f), 1))
        w = self.m.classifier[1].weight.view(1, -1, 1, 1)
        return out, torch.relu((f * w).sum(dim=1))

m = models.efficientnet_b0()
m.classifier[1] = nn.Linear(m.classifier[1].in_features, 1)
m.load_state_dict(torch.load("models/efficientnet_best.pt", map_location="cpu"))

torch.onnx.export(WithCam(m).eval(), (torch.zeros(1, 3, 224, 224),), "models/solarsight.onnx",
                  input_names=["x"], output_names=["logit", "cam"], dynamo=True, external_data=False)
print("Exported!")