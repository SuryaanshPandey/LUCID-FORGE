import os
import librosa
import numpy as np
import torch
import torch.nn as nn
from torchvision import transforms, models
from moviepy.editor import VideoFileClip, concatenate_videoclips
from tkinter import Tk, filedialog
from PIL import Image
import whisper
import sys

# 1. Model Setup


device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

base_model = models.resnet18(pretrained=False)
base_model.fc = nn.Identity()

class VideoClassifier(nn.Module):
    def __init__(self, base_model, num_classes):
        super(VideoClassifier, self).__init__()
        self.base_model = base_model
        self.fc = nn.Linear(512, num_classes)

    def forward(self, x):
        batch_size, num_frames, C, H, W = x.shape
        x = x.view(-1, C, H, W)
        features = self.base_model(x)
        features = features.view(batch_size, num_frames, -1)
        features = features.mean(dim=1)
        return self.fc(features)


# Load trained weights


num_classes = 2 
model = VideoClassifier(base_model, num_classes).to(device)
model.load_state_dict(torch.load("video_classifier_multiframe.pth", map_location=device))
model.eval()


# Transform frames to prevent stretching 


transform = transforms.Compose([
    transforms.ToPILImage(),
    transforms.Resize(224),
    transforms.Pad((0, 0, 0, 0), fill=0),
    transforms.CenterCrop((224, 224)),
    transforms.ToTensor(),
])




# Get file path from GUI
if len(sys.argv) < 2:
    raise ValueError("No video file path provided!")
video_path = sys.argv[1]

print("Selected video:", video_path)

clip = VideoFileClip(video_path, audio=True, fps_source="fps")


# 3. Extract audio and detect intervals


audio_path = "temp_audio.wav"
clip.audio.write_audiofile(audio_path, logger=None)

y, sr = librosa.load(audio_path, sr=None)
intervals = librosa.effects.split(y, top_db=30)
print(f"Detected {len(intervals)} intervals of sound")


# 4. Trim and classify each clip


# Create output folder

output_dir = "clips_output"
os.makedirs(output_dir, exist_ok=True)

output_clips = []
for i, (start, end) in enumerate(intervals):
    start_time, end_time = start / sr, end / sr
    subclip = clip.subclip(start_time, end_time)

# Save each trimmed clip

    output_path = os.path.join(output_dir, f"clip_{i}.mp4")
    subclip.write_videofile(
        output_path,
        codec="libx264",
        audio_codec="aac",
        verbose=False,
        logger=None,
        fps=clip.fps
    )
    output_clips.append(output_path)

# Classification

    duration = subclip.duration

# pick 8 evenly spaced frames, avoid last frame to prevent errors

    times = np.linspace(0, max(duration - 0.001, 0), 8)

    frames = []
    for t in times:
        frame = subclip.get_frame(t)
        frame_tensor = transform(frame)
        frames.append(frame_tensor)

    frames = torch.stack(frames).unsqueeze(0).to(device)

    with torch.no_grad():
        outputs = model(frames)
        pred = torch.argmax(outputs, dim=1).item()

    print(f"Clip {i} classified as: {pred}")


# 5. Merge all clips


clips = [VideoFileClip(c) for c in output_clips]
final = concatenate_videoclips(clips)

final.write_videofile(
    "final_trimmed.mp4",
    codec="libx264",
    audio_codec="aac",
    verbose=False,
    logger=None,
    fps=clip.fps
)

print(f"\nFinal trimmed video saved as final_trimmed.mp4")
print(f"Individual classified clips saved in '{output_dir}/'")

