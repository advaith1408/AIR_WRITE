# Air Writing Recognition System ✍️

A real-time computer vision-based application that allows users to write in the air using their index finger. Powered by **MediaPipe** (for hand tracking), **OpenCV** (for webcam & drawing rendering), and **EasyOCR** (for extracting hand-drawn text via deep learning), this tool acts as a magical virtual whiteboard!

## Features

- **Live Hand Tracking:** Buttery smooth finger tracking using MediaPipe's `tasks.vision` API.
- **Gesture Controls:** No frustrating timers or delays.
  - Squeeze/Pinch your thumb and index fingers to click UI buttons.
  - Squeeze/Pinch your thumb and index fingers over imported images to drag-and-drop them interactively!
- **Text Recognition:** Leverages the robust PyTorch-powered EasyOCR neural network to decode your drawings and outputs textual strings. It additionally preprocesses your handwriting with mathematical dilation and blurring for superior accuracy.
- **Exporters:** Export your active board into high-quality `.png` snapshots or automatically generate a fully-structured `.pptx` presentation deck dropping in your recognition text and image.
- **File System Imports:** Quickly ingest and drag `.jpg` or `.png` overlays for annotation via dynamic Tkinter filedialogs seamlessly integrated into the OpenCV live feed.

## Prerequisites

- Python 3.10+
- A compatible Webcam

## Installation

You can get up and running by constructing a virtual environment and installing the required packages via the `requirements.txt` file.

Simply paste the following command into your project directory terminal (PowerShell):
```powershell
python -m venv venv; venv\Scripts\python.exe -m pip install -r requirements.txt
```

*Note: The script utilizes the static weights model `hand_landmarker.task` directly located in the project's root for running MediaPipe's tasks API offline! Ensure this retains its location.*

## How To Use

Once your environment is active, execute the runner script to fire up the main loop:
```powershell
.\start.bat
```

**Drawing Mode:**
Raise *only* your **Index Finger** to engage the virtual ink. Once engaged on the canvas, simply move your hand to paint! The system registers moving-averages (EMA) to filter out jitter and stabilize your lines elegantly.

**Click & Drag (Selection) Mode:**
Bring your **Index Tip and Thumb Tip** together instantly to form a *Pinch*. Squeeze over UI buttons at the top toolbar to click them, or grab and drag an imported Picture around!
