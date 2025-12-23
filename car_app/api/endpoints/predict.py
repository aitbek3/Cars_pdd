from fastapi import APIRouter, File, UploadFile
from fastapi.responses import JSONResponse
from PIL import Image
import torch
from torchvision import transforms
from car_app.config import device
import torch.nn as nn
import os


class Exam(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(32, 64, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2)
        )
        self.fc = nn.Sequential(
            nn.Flatten(),
            nn.Linear(64 * 25 * 25, 128),
            nn.ReLU(),
            nn.Linear(128, 6)
        )

    def forward(self, x):
        x = self.conv(x)
        x = self.fc(x)
        return x


BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(__file__)
    )
)
MODEL_PATH = os.path.join(BASE_DIR, "model.pth")


router = APIRouter()

model = Exam()
model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
model.to(device)
model.eval()


classes = ['No entry', 'No parking', 'Pedestrian', 'Speed limit', 'Stop']


def transform_image(image_bytes):
    transform = transforms.Compose([
        transforms.Resize((100, 100)),
        transforms.ToTensor()
    ])
    image = Image.open(image_bytes).convert('RGB')
    return transform(image).unsqueeze(0)


@router.post("/predict")
async def predict(file: UploadFile = File(...)):
    try:
        image_tensor = transform_image(file.file).to(device)
        with torch.no_grad():
            outputs = model(image_tensor)
            _, predicted = torch.max(outputs, 1)
            confidence = torch.softmax(outputs, dim=1)[0][predicted].item()
            label = classes[predicted.item()]
        return {
            "label": label,
            "confidence": round(confidence, 2)
        }
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
