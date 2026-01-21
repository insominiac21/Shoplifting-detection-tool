# System Architecture - Shoplifting Detection

Detailed documentation of the system architecture, design patterns, and component interactions.

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture Diagram](#architecture-diagram)
3. [Component Details](#component-details)
4. [Data Flow](#data-flow)
5. [Detection Pipeline](#detection-pipeline)
6. [Design Patterns](#design-patterns)

---

## System Overview

The Shoplifting Detection System is a modular, scalable architecture designed for real-time video analysis using deep learning.

### Key Characteristics

- **Real-time Processing**: Processes video streams with minimal latency
- **Multi-source Support**: USB camera, DroidCam, IP Webcam
- **Web-based Monitoring**: Flask-based dashboard for live viewing
- **Event Logging**: JSON-based analytics with persistent storage
- **Configurable Detection**: Adjustable confidence thresholds and duration filtering

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    INPUT SOURCES                             │
├──────────────┬──────────────┬──────────────────────────────┤
│  USB Camera  │  DroidCam USB │  IP Webcam (Phone/IP Camera) │
└──────┬───────┴──────┬────────┴────────────┬─────────────────┘
       │              │                     │
       │              │  OpenCV VideoCapture
       │              │  (cv2.VideoCapture)
       │              │                     │
       └──────────────┴─────────────────────┘
                      │
              ┌───────▼────────┐
              │ Frame Capture  │
              │  & Resizing    │
              └───────┬────────┘
                      │
         ┌────────────▼─────────────┐
         │   Frame Optimization     │
         ├─────────────────────────┤
         │ - Frame Skip            │
         │ - Resolution Reduction  │
         │ - JPEG Compression      │
         └────────────┬─────────────┘
                      │
         ┌────────────▼──────────────────┐
         │  YOLOv8 Object Detection      │
         ├───────────────────────────────┤
         │ Model: shoplifting_weights.pt │
         │ Input: 640x480 (resized)      │
         │ Output: Bounding boxes + conf │
         └────────────┬──────────────────┘
                      │
         ┌────────────▼────────────────────┐
         │  Detection Post-Processing      │
         ├────────────────────────────────┤
         │ - Confidence Filtering          │
         │ - Class Classification          │
         │ - Duration Validation           │
         └────────────┬────────────────────┘
                      │
      ┌───────────────┼───────────────┐
      │               │               │
      ▼               ▼               ▼
┌──────────┐  ┌──────────┐  ┌────────────┐
│ CLI Mode │  │ Web Mode │  │ Analytics  │
│ Display  │  │ Dashboard│  │  Logging   │
└──────────┘  └──────────┘  └────────────┘
```

---

## Component Details

### 1. Camera Interface Layer

**Purpose**: Unified access to multiple camera sources

**Components**:
- `cv2.VideoCapture`: OpenCV camera capture
- USB detection logic
- Network stream connection handling

**Example**:
```python
# USB Camera
cap = cv2.VideoCapture(camera_index)

# IP Webcam
cap = cv2.VideoCapture("http://192.168.1.100:8080/video")

# DroidCam
cap = cv2.VideoCapture(droidcam_index)
```

---

### 2. Frame Processing Pipeline

**Purpose**: Optimize frames for model inference

**Processing Steps**:

1. **Frame Capture**
   - Read from camera source
   - Check for valid frame (ret=True)

2. **Resizing**
   - Reduce to target dimensions (480×360)
   - Maintain aspect ratio
   - Improve processing speed

3. **Frame Skipping**
   - Process every Nth frame
   - Reduce computational load
   - Trade-off: Latency vs accuracy

4. **Normalization**
   - Scale pixel values for model input
   - Handle color space (BGR)

---

### 3. Detection Model (YOLOv8)

**Model Details**:
- **Architecture**: YOLOv8 (You Only Look Once v8)
- **Training Data**: Custom shoplifting dataset
- **Input Size**: 640×480 (auto-scaled)
- **Output**: Bounding boxes + class probabilities + confidence scores

**Classes**:
- **Class 0**: Normal Shopping Behavior
- **Class 1**: Shoplifting Behavior

**Model Inference**:
```python
model = YOLO("configs/shoplifting_wights.pt")
results = model.predict(frame, verbose=False)

# Output format
# results[0].boxes.data: [x1, y1, x2, y2, confidence, class]
# results[0].boxes.xywh: [center_x, center_y, width, height]
# results[0].boxes.xyxy: [x1, y1, x2, y2]
```

---

### 4. Detection Post-Processing

**Purpose**: Filter predictions and reduce false positives

#### Confidence Filtering

```python
if confidence >= CONFIDENCE_THRESHOLD:
    # High confidence prediction
    process_detection()
```

**Thresholds**:
- Shoplifting: ≥ 0.80 (80%)
- Normal: ≥ 0.50 (50%)

#### Duration-Based Validation

Prevents false positives from momentary glitches:

```
┌─────────────────────────────────────────────────┐
│ Time: 0.0s ─ Detection starts (frame 100)       │
│       0.2s ─ Still detecting (frame 106)         │
│       0.5s ─ THRESHOLD CROSSED ◄─── Confirmed  │
│       0.7s ─ Still detecting (frame 121)         │
│       1.0s ─ Detection ends (frame 130)          │
│             ─ Event: 1.0 second duration        │
└─────────────────────────────────────────────────┘
```

#### Event Tracking

```python
# State machine for event detection
if shoplifting_detected:
    if not tracking:
        start_timer()
        tracking = True
    elif elapsed_time >= MIN_DURATION:
        confirm_event()
        log_to_analytics()
else:
    if tracking and elapsed_time >= MIN_DURATION:
        save_event(start_time, end_time, duration)
    reset_timer()
    tracking = False
```

---

### 5. Output Layers

#### A. CLI Mode (USB Camera)

**Display**:
- Real-time video window
- Bounding boxes with confidence
- Status overlay
- Frame counter

**Output Format**:
```
Frame: 145 | FPS: 28.5 | Status: Shoplifting | Confidence: 0.87
```

#### B. Web Dashboard (DroidCam, IP Webcam)

**Technology**: Flask + MJPEG streaming

**Components**:
- MJPEG stream encoder
- Real-time frame overlay
- HTML5 dashboard
- Event counter

**Routes**:
- `GET /` - Main dashboard page
- `GET /video_feed` - MJPEG video stream

---

### 6. Analytics & Logging

**Purpose**: Track and store detection events

**Storage Format**: JSON

**Data Structure**:
```json
{
  "analyses": [
    {
      "timestamp": "2025-01-21T10:30:45.123456",
      "input_type": "USB Camera",
      "verdict": "SHOPLIFTING DETECTED",
      "confidence_scores": {
        "average": 0.87,
        "maximum": 0.92,
        "total_frames": 245
      },
      "shoplifting_events": [
        {
          "event_number": 1,
          "start_time": "00:10",
          "end_time": "00:15",
          "duration_seconds": 5.2,
          "max_confidence": 0.92
        }
      ],
      "video_stats": {
        "total_frames": 1500,
        "duration_seconds": 50.0,
        "fps": 30.0
      }
    }
  ]
}
```

---

## Data Flow

### Detection Cycle (Per Frame)

```
┌──────────────────────────────────────────────┐
│ 1. CAPTURE FRAME                             │
│    └─ ret, frame = cap.read()                │
│                                               │
├──────────────────────────────────────────────┤
│ 2. PREPROCESS                                │
│    └─ Resize frame to 480×360                │
│    └─ Handle frame skipping                  │
│                                               │
├──────────────────────────────────────────────┤
│ 3. INFERENCE                                 │
│    └─ results = model.predict(frame)         │
│    └─ Extract boxes, confidence, classes     │
│                                               │
├──────────────────────────────────────────────┤
│ 4. POST-PROCESS                              │
│    └─ Filter by confidence threshold         │
│    └─ Separate classes (0=normal, 1=theft)   │
│                                               │
├──────────────────────────────────────────────┤
│ 5. DURATION VALIDATION                       │
│    └─ Check continuous detection duration    │
│    └─ Update event tracking state            │
│    └─ Log confirmed events                   │
│                                               │
├──────────────────────────────────────────────┤
│ 6. VISUALIZATION                             │
│    └─ Draw bounding boxes                    │
│    └─ Add text overlays                      │
│    └─ Apply color coding                     │
│                                               │
├──────────────────────────────────────────────┤
│ 7. OUTPUT                                    │
│    └─ Display window (CLI) or                │
│    └─ MJPEG stream (web)                     │
│    └─ Log to analytics.json                  │
└──────────────────────────────────────────────┘
```

---

## Detection Pipeline

### Two-Stage Filtering Process

#### Stage 1: Confidence Filtering
```
Detection
    │
    ├─ Confidence >= 80%? ──Yes─→ Continue to Stage 2
    │
    └─ No ──→ Discard
```

#### Stage 2: Duration Filtering
```
High-Confidence Detection
    │
    ├─ First occurrence? ──Yes─→ Start timer
    │
    ├─ Continuous for 0.5s? ──Yes─→ CONFIRM (Red box)
    │                                      │
    │                                      ├─→ Log event
    │                                      └─→ Save to JSON
    │
    └─ Detection ended? ──Yes─→ Check if logged
                                   │
                                   ├─ Yes: Keep log
                                   └─ No: Discard (too short)
```

---

## Design Patterns

### 1. Observer Pattern (Analytics)

Components subscribe to detection events:

```python
class AnalyticsLogger:
    def on_event_detected(self, event):
        self.log_to_json(event)

detector.attach_observer(AnalyticsLogger())
```

### 2. Strategy Pattern (Camera Selection)

Different camera strategies:

```python
class CameraStrategy:
    def connect(self): pass
    def read_frame(self): pass

class USBCamera(CameraStrategy):
    def connect(self):
        return cv2.VideoCapture(index)

class IPWebcam(CameraStrategy):
    def connect(self):
        return cv2.VideoCapture(url)
```

### 3. State Machine (Event Tracking)

Event states:

```
[IDLE] ──detect──→ [MONITORING] ──timeout──→ [IDLE]
                         │
                         ├──duration_ok──→ [CONFIRMED]
                         │                      │
                         │                      └──→ [LOGGED]
                         │
                         └──no_detection──→ [IDLE]
```

### 4. Template Method (Frame Processing)

```python
def process_frame(frame):
    frame = preprocess(frame)
    results = detect(frame)
    results = filter_results(results)
    frame = visualize(frame, results)
    return frame
```

---

## Performance Characteristics

### Latency

| Source | Latency | FPS |
|--------|---------|-----|
| USB Camera | 30-50ms | 28-32 |
| DroidCam USB | 100-150ms | 15-20 |
| IP Webcam | 150-200ms | 15-18 |

### Memory Usage

| Component | Memory (MB) |
|-----------|----------|
| YOLOv8 Model | 100-150 |
| Frame Buffer | 5-10 |
| Flask App | 50-100 |
| Total | 200-300 |

### CPU/GPU Load

| Scenario | CPU | GPU |
|----------|-----|-----|
| USB Camera | 35-45% | 40-60% (if available) |
| DroidCam | 25-35% | 20-40% |
| IP Webcam | 20-30% | 15-30% |

---

## Extensibility Points

### 1. Custom Detection Models

Replace the detection model:

```python
# Change model file
model = YOLO("custom_model.pt")

# Or use different architecture
model = YOLO("yolov8l.pt")  # Larger, more accurate
model = YOLO("yolov8n.pt")  # Smaller, faster
```

### 2. Additional Post-Processing

Add custom filtering:

```python
def custom_filter(detections):
    # Apply custom logic
    return filtered_detections
```

### 3. Alternative Output Formats

Support different analytics formats:

```python
# CSV export
# Database storage
# Cloud integration
# Alert system integration
```

---

## Security Considerations

1. **Data Privacy**: Store analytics securely
2. **Access Control**: Restrict dashboard access
3. **Model Protection**: Protect against adversarial attacks
4. **Compliance**: Ensure GDPR/CCPA compliance

---

## Future Enhancements

1. Multi-camera coordination
2. Distributed processing
3. Real-time alerts (email, SMS)
4. Mobile app integration
5. Cloud deployment options
6. Advanced analytics dashboard

---

**Last Updated**: January 2025
