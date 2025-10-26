import os
import pandas as pd
import torch
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms, models
import torch.nn as nn
import torch.optim as optim
from moviepy.editor import VideoFileClip
import numpy as np
from sklearn.model_selection import train_test_split


# 1. Dataset Paths

DATA_DIR = r"C:\DOWNLOADS\AI PROJECT\bloopers"
TRAIN_CSV = os.path.join(DATA_DIR, "train.csv")
VAL_CSV   = os.path.join(DATA_DIR, "validation.csv")


# 2. Fix CSV paths

def fix_paths(df, folder_name):
    df = df.copy()
    df["file"] = df["file"].apply(lambda x: os.path.join(DATA_DIR, folder_name, os.path.basename(x)))
    missing = [f for f in df["file"] if not os.path.exists(f)]
    if missing:
        print(f"[Warning] {len(missing)} missing files in {folder_name}. Example: {missing[:3]}")
    else:
        print(f"All files matched for {folder_name}")
    return df


# 3. Load CSVs


train_df = pd.read_csv(TRAIN_CSV)
val_df   = pd.read_csv(VAL_CSV)

train_df = fix_paths(train_df, "Train")
val_df   = fix_paths(val_df, "Validation")

print("Train CSV sample:\n", train_df.head())
print("Validation CSV sample:\n", val_df.head())


# 4. Video Dataset (multi-frame)


class VideoDataset(Dataset):
    def __init__(self, dataframe, transform=None, num_frames=8):
        self.dataframe = dataframe
        self.transform = transform
        self.num_frames = num_frames

    def __len__(self):
        return len(self.dataframe)

    def __getitem__(self, idx):
        row = self.dataframe.iloc[idx]
        video_path = row['file']
        
 # Load video safely

        clip = VideoFileClip(video_path).subclip(0, min(3, VideoFileClip(video_path).duration))
        duration = clip.duration
        
# Sample evenly spaced frames

        times = np.linspace(0, duration, self.num_frames, endpoint=False)
        frames = []
        for t in times:
            frame = clip.get_frame(t)
            if self.transform:
                frame = self.transform(frame)
            frames.append(frame)
        frames = torch.stack(frames)  # shape: [num_frames, C, H, W]
        label = int(row['label'])
        return frames, label


# 5. Transform (preprocess frames)


transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Resize((224, 224)),
])


# 6. Datasets & Loaders


train_dataset = VideoDataset(train_df, transform)
val_dataset   = VideoDataset(val_df, transform)

train_loader = DataLoader(train_dataset, batch_size=2, shuffle=True)
val_loader   = DataLoader(val_dataset, batch_size=2, shuffle=False)


# 7. Model (ResNet18 + temporal pooling)


device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
base_model = models.resnet18(pretrained=True)
base_model.fc = nn.Identity()  # remove classifier

class VideoClassifier(nn.Module):
    def __init__(self, base_model, num_classes):
        super(VideoClassifier, self).__init__()
        self.base_model = base_model
        self.fc = nn.Linear(512, num_classes)

    def forward(self, x):
        # x: [batch, num_frames, C, H, W]
        batch_size, num_frames, C, H, W = x.shape
        x = x.view(-1, C, H, W)  # merge batch & frames
        features = self.base_model(x)
        features = features.view(batch_size, num_frames, -1)
        features = features.mean(dim=1)  # temporal average pooling
        out = self.fc(features)
        return out

num_classes = len(train_df['label'].unique())
model = VideoClassifier(base_model, num_classes).to(device)


# 8. Loss & Optimizer


criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=1e-4)


# 9. Training Loop


epochs = 5

for epoch in range(epochs):
    model.train()
    running_loss = 0.0
    for inputs, labels in train_loader:
        inputs, labels = inputs.to(device), labels.to(device)
        optimizer.zero_grad()
        outputs = model(inputs)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()
        running_loss += loss.item()
    print(f"Epoch {epoch+1}/{epochs}, Loss: {running_loss/len(train_loader):.4f}")

# Validation

    model.eval()
    correct, total = 0, 0
    with torch.no_grad():
        for inputs, labels in val_loader:
            inputs, labels = inputs.to(device), labels.to(device)
            outputs = model(inputs)
            _, predicted = torch.max(outputs, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
    print(f"Validation Accuracy: {100 * correct / total:.2f}%")


# 10. Save final trained model


torch.save(model.state_dict(), "video_classifier_multiframe.pth")
print("Model saved as video_classifier_multiframe.pth")
