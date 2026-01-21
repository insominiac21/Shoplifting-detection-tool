# Setup Guide - Shoplifting Detection System

Complete setup instructions for running the Shoplifting Detection system.

## Prerequisites

- **Python**: Version 3.8 or higher
- **Operating System**: Windows, macOS, or Linux
- **Hardware**: 
  - Minimum: Intel i5 or equivalent (for CPU-based detection)
  - Recommended: NVIDIA GPU (CUDA compatible) for faster processing

---

## Installation Steps

### Step 1: Clone Repository

```bash
git clone https://github.com/yourusername/Shoplifting-Detection-using-yolov8.git
cd Shoplifting-Detection-using-yolov8
```

### Step 2: Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Verify Installation

```bash
python -c "import cv2; import torch; from ultralytics import YOLO; print('✓ All dependencies installed!')"
```

### Step 5: Download Model

The pre-trained model `shoplifting_wights.pt` should already be in the `configs/` folder. If missing:

1. Contact project maintainers for the model file
2. Place it in `configs/shoplifting_wights.pt`

---

## Configuration

### Adjust Detection Parameters

Edit [config/parameters.py](config/parameters.py):

```python
WIDTH = 500                              # Display window width
shoplifting_status = "Shoplifting"       # Detection status label
not_shoplifting_status = "Not Shoplifting"

cls0_rect_color = (0, 255, 255)         # Color for normal behavior (BGR)
cls1_rect_color = (0, 255, 0)           # Color for shoplifting detection
conf_color = (255, 255, 0)              # Color for confidence score
status_color = (0, 0, 255)              # Color for status text
```

### Adjust Confidence Thresholds

Edit the respective Python script:

**For USB Camera (`shoplifting_detection.py`):**
```python
# No threshold settings - uses model defaults
# To modify, edit the YOLO model prediction code
```

**For DroidCam (`shoplifting_detection_droidcam_web.py`):**
```python
SHOPLIFTING_CONFIDENCE_THRESHOLD = 0.80       # 80% confidence minimum
NORMAL_BEHAVIOR_CONFIDENCE_THRESHOLD = 0.50
MINIMUM_SHOPLIFT_DURATION = 0.5               # Must detect for 0.5+ seconds
```

**For IP Webcam (`live_web_stream.py`):**
```python
SHOPLIFTING_CONFIDENCE_THRESHOLD = 0.80
NORMAL_BEHAVIOR_CONFIDENCE_THRESHOLD = 0.50
MINIMUM_SHOPLIFT_DURATION = 0.5
```

---

## Camera Setup

### Option 1: USB Camera

**Requirements:**
- USB camera or webcam connected to computer
- Camera drivers installed

**Verification:**
```bash
python shoplifting_detection.py
```

The script will auto-detect the camera. If not found, check:
1. Camera connection
2. Camera drivers in Device Manager
3. Try different USB ports

---

### Option 2: DroidCam USB

**Requirements:**
- DroidCam app installed on Android phone (Google Play Store)
- DroidCam Windows Client installed (https://www.dev47apps.com/)
- USB cable or WiFi connection

**Installation:**
1. Install [DroidCam app](https://play.google.com/store/apps/details?id=com.dev47apps.droidcam) on phone
2. Install [DroidCam Windows Client](https://www.dev47apps.com/)
3. Enable USB Debugging on phone:
   - Settings → Developer Options → USB Debugging
4. Connect phone via USB
5. Launch DroidCam Client on PC
6. Wait for "Connected" status

**Verification:**
```bash
python shoplifting_detection_droidcam_web.py
```

Then open: `http://localhost:5000`

---

### Option 3: IP Webcam

**Requirements:**
- Android phone with IP Webcam app
- Same WiFi network for PC and phone

**Installation:**
1. Install [IP Webcam app](https://play.google.com/store/apps/details?id=com.pas.webcam)
2. Launch app on phone
3. Note the IP address (e.g., `http://192.168.1.100:8080`)

**Configuration:**

Edit `live_web_stream.py`:

```python
USE_PHONE_CAMERA = True
PHONE_CAMERA_URL = "http://192.168.1.100:8080/video"  # Replace with your IP
```

**Verification:**
```bash
python live_web_stream.py
```

Then open: `http://localhost:5000`

---

## GPU Acceleration (Optional)

For faster processing with NVIDIA GPU:

1. **Install CUDA** (https://developer.nvidia.com/cuda-downloads)

2. **Install cuDNN** (https://developer.nvidia.com/cudnn)

3. **Install GPU-compatible PyTorch:**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

4. **Verify GPU:**
```bash
python -c "import torch; print(torch.cuda.is_available())"
```

---

## Troubleshooting

### Camera Not Detected

**Error**: `✗ No camera found!`

**Solutions:**
- Check camera is plugged in and drivers installed
- Try different USB ports
- Restart application
- Check Device Manager for unknown devices

### Model Loading Error

**Error**: `RuntimeError: Model not found`

**Solutions:**
- Ensure `configs/shoplifting_wights.pt` exists
- Check file size (~100MB+)
- Verify file path (use backslashes on Windows)
- Download fresh model if corrupted

### Low FPS / High Latency

**Solutions:**
1. Reduce frame size:
   ```python
   FRAME_WIDTH = 320
   FRAME_HEIGHT = 240
   ```

2. Increase frame skip:
   ```python
   FRAME_SKIP = 2  # Process every 2nd frame
   ```

3. Close other applications

4. Use GPU acceleration

### Web Dashboard Not Loading

**Error**: `Connection refused`

**Solutions:**
- Ensure Flask is running (no errors in terminal)
- Check port 5000 is not in use:
  ```bash
  netstat -ano | findstr :5000  # Windows
  lsof -i :5000                 # macOS/Linux
  ```
- Try different port (edit script)
- Check firewall settings

### DroidCam Connection Issues

**Solutions:**
1. Verify USB Debugging enabled
2. Reinstall USB drivers for phone
3. Try WiFi instead of USB
4. Check DroidCam shows "Connected" status
5. Restart DroidCam Client

---

## Running the System

### USB Camera (Command Line)

```bash
python shoplifting_detection.py
```

Press `q` to quit.

### DroidCam (Web Dashboard)

```bash
python shoplifting_detection_droidcam_web.py
```

Open: `http://localhost:5000`

Press `Ctrl+C` to stop and save analytics.

### IP Webcam (Web Dashboard)

```bash
python live_web_stream.py
```

Open: `http://localhost:5000`

Press `Ctrl+C` to stop and save analytics.

---

## Output & Analytics

### Console Output

The system displays real-time information:

```
Frame: 145 | FPS: 28.5 | Status: Shoplifting | Confidence: 0.87
```

### Analytics File

Events are saved to `analytics.json`:

```json
{
  "analyses": [
    {
      "timestamp": "2025-01-21T10:30:45.123456",
      "verdict": "SHOPLIFTING DETECTED",
      "shoplifting_events": [
        {
          "event_number": 1,
          "start_time": "00:10",
          "end_time": "00:15",
          "duration_seconds": 5.2
        }
      ]
    }
  ]
}
```

---

## Performance Tips

1. **Use GPU**: Significant speed improvement for processing
2. **Reduce Resolution**: Lower frame size = faster processing
3. **Frame Skipping**: Process every Nth frame for lighter load
4. **Close Other Apps**: Free up CPU resources
5. **Good Lighting**: Better detection accuracy
6. **Camera Positioning**: Optimal angle for behavior capture

---

## Next Steps

1. Run system on your desired input source
2. Monitor web dashboard (if using DroidCam/IP Webcam)
3. Check `analytics.json` for event logs
4. Fine-tune confidence thresholds based on results
5. Consider training custom model with your store footage

---

## Support

For issues or questions:
- Check [troubleshooting section](#troubleshooting)
- Review main [README.md](README.md)
- Open GitHub issue with detailed error logs

---

**Last Updated**: January 2025
