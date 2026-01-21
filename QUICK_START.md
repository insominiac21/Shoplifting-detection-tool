# Quick Start Guide

Get the Shoplifting Detection System running in 5 minutes!

## Prerequisites

- Python 3.8+ installed
- One of: USB camera, DroidCam app, or IP Webcam app

## Installation (3 minutes)

```bash
# 1. Clone repository
git clone https://github.com/yourusername/Shoplifting-Detection-using-yolov8.git
cd Shoplifting-Detection-using-yolov8

# 2. Create virtual environment
python -m venv venv

# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

## Choose Your Method

### Method 1: USB Camera (Fastest) ⚡

```bash
python shoplifting_detection.py
```

- No setup needed
- Press `q` to quit
- See analytics in `analytics.json`

---

### Method 2: DroidCam USB

**Setup (2 minutes):**
1. Install DroidCam app on phone (Google Play Store)
2. Install DroidCam Windows Client (https://www.dev47apps.com/)
3. Enable USB Debugging on phone (Settings → Developer Options)
4. Connect phone via USB
5. Launch DroidCam Client - wait for "Connected"

**Run:**
```bash
python shoplifting_detection_droidcam_web.py
```

Open browser: `http://localhost:5000`

Press `Ctrl+C` to stop

---

### Method 3: IP Webcam (Best for Flexibility) 📱

**Setup (2 minutes):**
1. Install IP Webcam app on phone (Google Play Store)
2. Launch the app
3. Note the IP address shown (e.g., `http://192.168.1.100:8080`)

**Configure:**
Edit `live_web_stream.py`:
```python
USE_PHONE_CAMERA = True
PHONE_CAMERA_URL = "http://YOUR_PHONE_IP:8080/video"  # Replace with actual IP
```

**Run:**
```bash
python live_web_stream.py
```

Open browser: `http://localhost:5000`

Press `Ctrl+C` to stop

---

## Understanding the Output

### Dashboard (Web Version)

- 🔴 **Red Box** = Shoplifting CONFIRMED (≥0.5 seconds continuous)
- 🟡 **Yellow Box** = ALERT (monitoring duration)
- 🟢 **Green Box** = Normal Behavior
- **Percentage** = Confidence score (0-100%)

### Console Output (USB Version)

```
Frame: 145 | FPS: 28.5 | Status: Shoplifting | Confidence: 0.87
Frame: 146 | FPS: 28.3 | Status: Not Shoplifting | Confidence: 0.92
```

### Analytics File

Check `analytics.json` for:
- Detection verdict
- Shoplifting events (start/end time, duration)
- Confidence scores
- Total frames processed
- Session statistics

---

## Common Issues & Quick Fixes

### "No camera found"
- Check camera is plugged in
- Try different USB port
- Restart script

### "Model not found"
- Verify `configs/shoplifting_wights.pt` exists (~150MB file)
- Check file path is correct

### "Connection refused" (Web version)
- Make sure script is still running (no errors)
- Try http://127.0.0.1:5000 instead of localhost
- Check port 5000 isn't used by another app

### Low FPS / Freezing
- Reduce resolution in script
- Increase frame skip (process fewer frames)
- Close other programs

### DroidCam not found
- Check DroidCam Client shows "Connected"
- Enable USB Debugging on phone
- Reinstall USB drivers for phone

---

## Configuration Tips

### Want Less False Positives?

Increase minimum detection duration:

```python
MINIMUM_SHOPLIFT_DURATION = 1.0  # Require 1 second instead of 0.5
```

### Want Better Performance?

```python
FRAME_WIDTH = 320    # Reduce resolution
FRAME_HEIGHT = 240
FRAME_SKIP = 2       # Skip frames
JPEG_QUALITY = 50    # Lower quality
```

### Want Higher Accuracy?

```python
SHOPLIFTING_CONFIDENCE_THRESHOLD = 0.90  # More strict
MINIMUM_SHOPLIFT_DURATION = 0.2         # Detect faster
```

---

## Next Steps

1. **Read Full Documentation**
   - [README.md](README.md) - Comprehensive guide
   - [SETUP.md](SETUP.md) - Detailed installation
   - [ARCHITECTURE.md](ARCHITECTURE.md) - System design

2. **Check Results**
   - Open `analytics.json` to see detections
   - Review confidence scores
   - Adjust thresholds if needed

3. **Deploy System**
   - Set up 24/7 monitoring
   - Configure custom thresholds
   - Integrate with security system (optional)

---

## Reference Papers

This system is based on:

1. **"Shoplifting Detection Using YOLOv8"**  
   IJIRT Publication 188398  
   https://ijirt.org/publishedpaper/IJIRT188398_PAPER.pdf

2. **"Anomaly Detection using Edge Computing in Video Surveillance System"**  
   D. R. Patrikar and M. R. Parate, arXiv 2021  
   https://arxiv.org/pdf/2107.02778

---

## Troubleshooting Videos

If stuck:
1. Check [SETUP.md troubleshooting section](SETUP.md#troubleshooting)
2. Search GitHub issues
3. Open new GitHub issue with error message and system info

---

## System Requirements

- **CPU**: Intel i5 or equivalent (for real-time detection)
- **RAM**: 4GB minimum, 8GB+ recommended
- **GPU**: NVIDIA GPU optional (for faster processing)
- **Storage**: 500MB free for system + model

---

## Performance Expectations

| Method | FPS | Latency | Accuracy |
|--------|-----|---------|----------|
| USB Camera | 28-32 | 30-50ms | Very High |
| DroidCam USB | 15-20 | 100-150ms | High |
| IP Webcam | 15-18 | 150-200ms | High |

---

## What's Next?

After successful setup:

- ✅ Monitor live detection
- ✅ Review analytics in `analytics.json`
- ✅ Adjust confidence thresholds
- ✅ Train custom model (optional)
- ✅ Integrate with existing systems
- ✅ Deploy to production

---

## Support & Help

- **Questions?** Check [README.md FAQ section](README.md#troubleshooting)
- **Issues?** See [SETUP.md troubleshooting](SETUP.md#troubleshooting)
- **Want to contribute?** Read [CONTRIBUTING.md](CONTRIBUTING.md)

---

**You're all set! Happy detecting! 🎉**

For detailed information, see the full documentation:
- [README.md](README.md)
- [SETUP.md](SETUP.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
