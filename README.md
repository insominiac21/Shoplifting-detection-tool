# Shoplifting Detection Using YOLOv8

A real-time computer vision system for detecting and preventing shoplifting incidents in retail environments using the advanced YOLOv8 deep learning model.

## 📋 Table of Contents

- [Overview](#overview)
- [Approach & Methodology](#approach--methodology)
- [Technical Stack](#technical-stack)
- [Dataset Information](#dataset-information)
- [Installation](#installation)
- [Usage](#usage)
  - [Option 1: USB Camera Detection](#option-1-usb-camera-detection)
  - [Option 2: DroidCam Web Stream](#option-2-droidcam-web-stream)
  - [Option 3: Live Web Streaming](#option-3-live-web-streaming)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [Results & Analytics](#results--analytics)
- [References](#references)
- [Contributing](#contributing)

---

## Overview

This project implements an intelligent retail security system that uses **YOLOv8**, a state-of-the-art object detection model, to identify suspicious shoplifting behaviors in real-time. The system can process video feeds from multiple sources (USB cameras, DroidCam, IP webcams) and provides instant alerts with confidence scores.

**Key Features:**
- Real-time detection with minimal latency (~30-50ms)
- Multiple input sources: USB Camera, DroidCam, IP Webcam
- Web-based dashboard for live monitoring
- Event analytics and logging
- Adjustable confidence thresholds
- Automatic event duration filtering to reduce false positives

---

## Approach & Methodology

### System Architecture

The shoplifting detection system employs the following methodology:

1. **Video Acquisition**: Captures frames from multiple sources in real-time
2. **Frame Processing**: Resizes and normalizes frames for optimal model performance
3. **Object Detection**: Uses YOLOv8 pre-trained model to identify shoplifting behaviors
4. **Confidence Filtering**: Applies confidence thresholds to filter out uncertain predictions
5. **Duration-Based Validation**: Requires minimum continuous detection duration to confirm incidents
6. **Real-time Visualization**: Displays bounding boxes with confidence scores
7. **Analytics Logging**: Records all events for historical analysis

### Detection Model

The system uses **YOLOv8** (You Only Look Once v8), which offers:
- **Single-stage detection**: Processes entire image in one pass (faster than two-stage detectors)
- **High accuracy**: Trained on custom shoplifting dataset
- **Low latency**: Suitable for real-time applications
- **Scalability**: Can be optimized for edge devices

### Confidence Thresholds

- **Shoplifting Detection**: 80% confidence required
- **Normal Behavior**: 50% confidence required
- **Minimum Duration**: 0.5 seconds of continuous detection to confirm event

---

## Technical Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| **Deep Learning Framework** | PyTorch | 2.2.0 |
| **Object Detection Model** | YOLOv8 (Ultralytics) | 8.0.0+ |
| **Computer Vision** | OpenCV | 4.5.0+ |
| **Web Framework** | Flask | 2.0.0+ |
| **Image Processing** | NumPy, Pillow | 1.21.0+, 8.0.0+ |
| **Video Utilities** | imutils | 0.5.4+ |
| **Language** | Python | 3.8+ |

---

## Dataset Information

### Training Data

The YOLOv8 model (`shoplifting_weights.pt`) was trained on a custom dataset containing:

- **Positive Samples (Shoplifting)**: Video frames and annotations showing suspicious theft behaviors
- **Negative Samples (Normal Behavior)**: Regular shopping activities for baseline comparison
- **Diverse Scenarios**: Multiple store environments, lighting conditions, and camera angles

### Data Characteristics

- **Frame Resolution**: 640×480 pixels
- **Frame Rate**: 30 FPS
- **Annotation Format**: YOLO format (class label + normalized bounding box coordinates)
- **Classes**: 
  - Class 0: Normal Shopping Behavior
  - Class 1: Shoplifting Behavior

### Custom Training

To train the model on your own dataset:

```bash
from ultralytics import YOLO

# Load pre-trained model
model = YOLO('yolov8n.pt')  # nano model for faster training

# Train on custom dataset
results = model.train(
    data='path/to/dataset/data.yaml',
    epochs=100,
    imgsz=640,
    device=0  # GPU device index
)
```

---

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- For USB Camera: OpenCV and proper camera drivers
- For DroidCam: DroidCam app installed on phone and DroidCam Windows client

### Step 1: Clone Repository

```bash
git clone https://github.com/yourusername/Shoplifting-Detection-using-yolov8.git
cd Shoplifting-Detection-using-yolov8
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Verify Installation

```bash
python -c "import cv2; import torch; from ultralytics import YOLO; print('✓ All dependencies installed successfully!')"
```

---

## Usage

The system supports three different input methods. Choose based on your needs:

### Option 1: USB Camera Detection

**Best for**: Local retail stores with fixed camera installations

**Prerequisites**:
- USB camera or webcam connected to computer
- Windows/Linux with camera drivers installed

**How to Run**:

```bash
python shoplifting_detection.py
```

**Features**:
- Auto-detects USB camera (index 0)
- Real-time local processing
- Lowest latency (~30-50ms)
- No network dependency
- Local file storage for analytics

**Controls**:
- Press `q` to quit the application
- Displays real-time FPS and confidence scores
- Logs events to `analytics.json`

**Sample Output**:
```
==============================================================
SHOPLIFTING DETECTION - USB CAMERA
==============================================================
Searching for USB camera...

✓ Found camera at index 0
Press 'q' to stop the live feed
==============================================================

Frame: 145 | FPS: 28.5 | Status: Not Shoplifting | Confidence: 0.92
Frame: 146 | FPS: 28.3 | Status: Shoplifting | Confidence: 0.87
```

---

### Option 2: DroidCam Web Stream

**Best for**: Mobile phone camera via USB or WiFi connection

**Prerequisites**:
- DroidCam app installed on Android phone (free from Google Play Store)
- DroidCam Windows client installed (https://www.dev47apps.com/)
- Phone connected via USB cable or WiFi to same network
- USB drivers installed for phone

**Setup Instructions**:

1. **Install DroidCam on Phone**:
   - Download from Google Play Store: https://play.google.com/store/apps/details?id=com.dev47apps.droidcam
   - Open the app on your phone

2. **Install DroidCam Windows Client**:
   - Download from: https://www.dev47apps.com/
   - Install and launch the client

3. **Connect Phone to Computer**:
   - **USB Connection**: Connect phone via USB cable → Enable "USB debugging" in Developer Options
   - **WiFi Connection**: Ensure phone and PC are on same WiFi network

4. **Start DroidCam**:
   - Open DroidCam on phone
   - Select "USB" or "WiFi" connection mode
   - DroidCam client on PC should show "Connected"

**How to Run**:

```bash
python shoplifting_detection_droidcam_web.py
```

**Features**:
- Web-based dashboard (http://localhost:5000)
- Real-time video feed from phone camera
- Mobile camera mobility for flexible placement
- Reduced bandwidth configuration for stable connection
- Event detection and analytics

**Web Interface**:
- URL: `http://localhost:5000`
- Real-time video stream
- Live detection statistics
- Confidence scores
- Event counter

**Performance Optimization**:
The script includes optimization settings:
```python
FRAME_SKIP = 1          # Process every frame (1=all, 2=skip half)
TARGET_FPS = 15         # Reduced FPS for mobile stability
JPEG_QUALITY = 70       # Balanced quality/bandwidth
FRAME_WIDTH = 480       # Reduced resolution for phone
FRAME_HEIGHT = 360
```

Adjust these values if you experience frame drops or latency issues.

---

### Option 3: Live Web Streaming

**Best for**: IP camera or phone with IP Webcam app

**Prerequisites**:
- IP Webcam app on Android phone (free from Google Play Store)
- Phone on same network as computer
- Flask web framework installed

**Setup Instructions**:

1. **Install IP Webcam on Phone**:
   - Download from Google Play Store: https://play.google.com/store/apps/details?id=com.pas.webcam
   - Launch the app on your phone
   - Note the IP address displayed (e.g., http://192.168.1.100:8080)

2. **Configure IP Address in Script**:
   Edit `live_web_stream.py`:
   ```python
   USE_PHONE_CAMERA = True
   PHONE_CAMERA_URL = "http://192.168.1.100:8080/video"  # Replace with your phone's IP
   ```

3. **Verify Connection**:
   - Open browser and navigate to IP address
   - Should see live video stream from phone

**How to Run**:

```bash
python live_web_stream.py
```

**Features**:
- Web-based real-time dashboard
- Support for local USB camera (set USE_PHONE_CAMERA = False)
- Network-based deployment for remote monitoring
- Analytics dashboard
- Event history logging

**Web Interface**:
- URL: `http://localhost:5000`
- Real-time MJPEG stream
- Live detection status
- Confidence statistics
- Event analytics

**Configuration Options**:

```python
# Camera Source
USE_PHONE_CAMERA = True
PHONE_CAMERA_URL = "http://192.168.1.100:8080/video"

# Performance
FRAME_SKIP = 1              # Process every Nth frame
TARGET_FPS = 15             # Target frames per second
JPEG_QUALITY = 70           # JPEG compression (1-100)
FRAME_WIDTH = 480           # Frame width in pixels
FRAME_HEIGHT = 360          # Frame height in pixels

# Detection
SHOPLIFTING_CONFIDENCE_THRESHOLD = 0.80
NORMAL_BEHAVIOR_CONFIDENCE_THRESHOLD = 0.50
MINIMUM_SHOPLIFT_DURATION = 0.5  # Seconds
```

---

## Project Structure

```
Shoplifting-Detection-using-yolov8/
├── README.md                              # Main documentation
├── requirements.txt                       # Python dependencies
├── analytics.json                         # Event logs and statistics
│
├── shoplifting_detection.py               # USB Camera detection (CLI)
├── shoplifting_detection_droidcam_web.py # DroidCam web dashboard
├── live_web_stream.py                    # IP Webcam/Web streaming
│
├── config/
│   ├── __init__.py
│   └── parameters.py                     # Configurable parameters
│
├── configs/
│   └── shoplifting_weights.pt            # Pre-trained YOLOv8 model
│
├── res/                                   # Resources directory
├── Samples/
│   ├── inputs/                           # Sample input videos
│   └── outputs/                          # Sample detection outputs
│
└── .gitignore                            # Git ignore rules
```

---

## Configuration

### parameters.py

Customize detection behavior in [config/parameters.py](config/parameters.py):

```python
WIDTH = 500                                    # Display width for UI

# Status messages
start_status = "Loading..."
shoplifting_status = "Shoplifting"
not_shoplifting_status = "Not Shoplifting"

# Bounding box colors (BGR format)
cls0_rect_color = (0, 255, 255)               # Yellow: Normal behavior
cls1_rect_color = (0, 255, 0)                 # Green: Shoplifting
conf_color = (255, 255, 0)                    # Cyan: Confidence score
status_color = (0, 0, 255)                    # Red: Status text

frame_name = "Shoplifting Detection"
quit_key = 'q'                                # Key to exit application
```

### Confidence Thresholds

Edit the respective Python file to adjust detection sensitivity:

**For USB Camera**:
```python
SHOPLIFTING_CONFIDENCE_THRESHOLD = 0.80       # Increase for fewer false positives
NORMAL_BEHAVIOR_CONFIDENCE_THRESHOLD = 0.50
```

**For Web Streams**:
```python
MINIMUM_SHOPLIFT_DURATION = 0.5               # Minimum seconds to confirm incident
```

---

## Results & Analytics

### Event Logging

All detected events are logged in `analytics.json`:

```json
{
  "session_start": "2025-01-21T10:30:45.123456",
  "total_frames_processed": 5420,
  "total_runtime_seconds": 180.5,
  "average_fps": 30.0,
  "shoplifting_events": [
    {
      "event_id": 1,
      "start_frame": 145,
      "end_frame": 156,
      "duration_seconds": 0.37,
      "average_confidence": 0.87,
      "timestamp": "2025-01-21T10:32:15.456789"
    }
  ],
  "statistics": {
    "total_shoplifting_events": 3,
    "average_event_duration": 0.65,
    "average_confidence": 0.85,
    "false_positive_rate": 0.05
  }
}
```

### Performance Metrics

The system tracks:
- **FPS (Frames Per Second)**: Real-time processing speed
- **Latency**: Time from frame capture to detection output
- **Confidence Scores**: Prediction confidence for each detection
- **Event Duration**: How long suspicious behavior is detected
- **Processing Load**: CPU/GPU utilization

---

## References

This project builds upon cutting-edge research in video surveillance and anomaly detection:

### Primary Reference

**"Shoplifting Detection Using YOLOv8"** - IJIRT Publication  
Volume: 188398  
Link: [IJIRT188398_PAPER.pdf](https://ijirt.org/publishedpaper/IJIRT188398_PAPER.pdf?utm_source=chatgpt.com)

This paper details the architecture and training methodology for detecting retail theft behaviors using YOLOv8, including dataset construction and real-world deployment considerations.

### Secondary Reference

**"Anomaly Detection using Edge Computing in Video Surveillance System"**  
Authors: D. R. Patrikar and M. R. Parate  
Publication: arXiv, 2021  
Link: [arXiv:2107.02778](https://arxiv.org/pdf/2107.02778)

This paper discusses edge computing approaches for efficient video surveillance, providing insights into deploying detection systems on resource-constrained devices.

### Related Literature

- **YOLOv8 Official Documentation**: https://docs.ultralytics.com/
- **PyTorch Documentation**: https://pytorch.org/docs/
- **OpenCV Documentation**: https://docs.opencv.org/

---

## Performance Benchmarks

| Setup | Resolution | FPS | Latency | CPU Usage |
|-------|-----------|-----|---------|-----------|
| USB Camera | 640×480 | 28-32 | 30-50ms | 35-45% |
| DroidCam | 480×360 | 15-20 | 100-150ms | 25-35% |
| IP Webcam | 480×360 | 15-18 | 150-200ms | 20-30% |

*Benchmarks measured on: Intel i5-10400 CPU, 16GB RAM, NVIDIA GTX 1650*

---

## Troubleshooting

### Camera Not Found
```
✗ No USB camera found!
```
**Solution**:
- Check camera is properly connected
- Verify camera drivers are installed
- Try different USB ports
- Check Device Manager for unknown devices

### Model Loading Error
```
RuntimeError: Model file not found: configs\shoplifting_weights.pt
```
**Solution**:
- Ensure `shoplifting_weights.pt` exists in `configs/` folder
- Check file path is correct (use backslashes for Windows)
- Verify file is not corrupted (check file size ~100MB)

### Low FPS Performance
**Solutions**:
- Reduce `FRAME_WIDTH` and `FRAME_HEIGHT`
- Increase `FRAME_SKIP` to process fewer frames
- Close other applications to free CPU
- Use GPU acceleration (check CUDA installation)

### DroidCam Connection Issues
**Solutions**:
- Verify phone is in Developer Mode
- Check USB cable for damage
- Reinstall USB drivers for phone
- Try WiFi connection instead of USB
- Ensure both devices on same network

---

## License

This project is provided for educational and research purposes. Ensure compliance with applicable laws when deploying in retail environments.

---

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/improvement`)
3. Commit changes (`git commit -am 'Add new feature'`)
4. Push to branch (`git push origin feature/improvement`)
5. Submit a Pull Request

---

## Contact & Support

For questions, issues, or suggestions:
- Open an issue on GitHub
- Submit a pull request with improvements
- Provide detailed error messages and system information

---

**Last Updated**: January 2025  
**Status**: Active Development
