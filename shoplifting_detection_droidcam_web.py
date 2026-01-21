"""
Shoplifting Detection System - DroidCam Web Stream Mode
=======================================================

This script performs real-time shoplifting detection using DroidCam USB connection.
Ideal for mobile cameras with web-based monitoring dashboard.

Features:
    - DroidCam USB camera input (via DroidCam app on phone)
    - Web-based real-time monitoring dashboard
    - Duration-based filtering to reduce false positives
    - Frame optimization for mobile cameras
    - Event logging and analytics
    - Real-time status and confidence display

Setup Requirements:
    1. Install DroidCam app on Android phone
    2. Install DroidCam Windows client
    3. Connect phone via USB or WiFi
    4. Ensure DroidCam shows 'Connected' status

Usage:
    python shoplifting_detection_droidcam_web.py
    Then open: http://localhost:5000

References:
    - YOLOv8: https://docs.ultralytics.com/
    - DroidCam: https://www.dev47apps.com/
    - Paper: Shoplifting Detection Using YOLOv8 (IJIRT 188398)
    - Paper: Anomaly Detection using Edge Computing (arXiv:2107.02778)

Author: Hackwise IIM Indore
Date: January 2025
"""

import cv2
from flask import Flask, render_template, Response
import threading
from ultralytics import YOLO
import numpy as np
import json
from datetime import datetime
import os
import time

app = Flask(__name__)

# ============================================================
# DROIDCAM CONFIGURATION
# ============================================================

print("\n" + "="*70)
print("SEARCHING FOR DROIDCAM USB CAMERA...")
print("="*70)

camera_index = None
for idx in range(1, 5):
    cap_test = cv2.VideoCapture(idx)
    if cap_test.isOpened():
        ret, test_frame = cap_test.read()
        if ret and test_frame is not None:
            print(f"✓ Found DroidCam at index {idx}")
            camera_index = idx
            cap_test.release()
            break
    cap_test.release()

if camera_index is None:
    print("✗ DroidCam not found!")
    print("\nTroubleshooting:")
    print("  1. DroidCam app must be installed on phone")
    print("  2. Phone must be connected via USB")
    print("  3. DroidCam Windows Client must be installed")
    print("  4. Check DroidCam shows 'Connected' status")
    print("  5. Enable USB debugging on phone (Settings > Developer Options)")
    exit(1)

# ============================================================
# FRAME OPTIMIZATION
# ============================================================
# These settings reduce bandwidth and frame loss for mobile cameras

FRAME_SKIP = 1              # Process every Nth frame (1=all, 2=skip half, etc.)
TARGET_FPS = 15             # Lower FPS reduces bandwidth (default MJPEG is 30)
JPEG_QUALITY = 70           # JPEG compression (1-100): lower = less bandwidth
FRAME_WIDTH = 480           # Frame width in pixels
FRAME_HEIGHT = 360          # Frame height in pixels

# ============================================================
# DETECTION CONFIGURATION
# ============================================================

# Confidence thresholds for detection
SHOPLIFTING_CONFIDENCE_THRESHOLD = 0.80         # Minimum confidence for shoplifting
NORMAL_BEHAVIOR_CONFIDENCE_THRESHOLD = 0.50     # Minimum confidence for normal behavior

# Duration-based filtering to prevent false positives
MINIMUM_SHOPLIFT_DURATION = 0.5                 # Min seconds of continuous detection

# ============================================================
# ANALYTICS CONFIGURATION
# ============================================================

ANALYTICS_FILE = "analytics.json"
start_time = datetime.now()
frame_count = 0
shoplifting_events = []
current_shoplifting_event = None
all_confidence_scores = []

# Duration tracking
shoplifting_detection_start_time = None
consecutive_shoplifting_frames = 0

# ============================================================
# MODEL & CAMERA INITIALIZATION
# ============================================================

print("\nLoading YOLOv8 model...", end=" ")
try:
    model = YOLO(r"configs\shoplifting_wights.pt")
    print("✓")
except Exception as e:
    print(f"✗\nError: {e}")
    print("Ensure 'configs/shoplifting_wights.pt' exists")
    exit(1)

# Initialize camera capture
cap = cv2.VideoCapture(camera_index)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Minimize buffer for lower latency

camera_source = f"DroidCam USB (Index {camera_index})"

# ============================================================
# COLOR CONFIGURATION (BGR format)
# ============================================================

cls0_rect_color = (0, 255, 0)       # Green for normal behavior
cls1_rect_color = (0, 0, 255)       # Red for shoplifting
conf_color = (255, 255, 0)          # Cyan for confidence scores
status_color = (0, 255, 255)        # Yellow for status messages

# ============================================================
# ANALYTICS FUNCTIONS
# ============================================================

def save_analytics_to_json():
    """Save analytics session to JSON file"""
    global shoplifting_events, all_confidence_scores, frame_count
    
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    fps = frame_count / duration if duration > 0 else 0
    
    # Prepare analysis record
    analysis = {
        "timestamp": start_time.isoformat(),
        "video_file": camera_source,
        "input_type": "DroidCam USB",
        "session_start": start_time.isoformat(),
        "session_end": end_time.isoformat(),
        "verdict": "SHOPLIFTING DETECTED" if shoplifting_events else "NO SHOPLIFTING",
        "confidence_scores": {
            "average": float(np.mean(all_confidence_scores)) if all_confidence_scores else 0,
            "maximum": float(np.max(all_confidence_scores)) if all_confidence_scores else 0,
            "total_frames": len(all_confidence_scores)
        },
        "shoplifting_events": [
            {
                "event_number": idx + 1,
                "start_time": event["start"],
                "end_time": event["end"],
                "duration_seconds": event["duration"],
                "max_confidence": event["max_confidence"]
            }
            for idx, event in enumerate(shoplifting_events)
        ],
        "video_stats": {
            "total_frames": frame_count,
            "duration_seconds": duration,
            "fps": fps
        }
    }
    
    # Load existing analytics or create new
    if os.path.exists(ANALYTICS_FILE):
        try:
            with open(ANALYTICS_FILE, 'r') as f:
                data = json.load(f)
        except:
            data = {"analyses": []}
    else:
        data = {"analyses": []}
    
    # Append new analysis
    data["analyses"].append(analysis)
    
    # Save to JSON
    with open(ANALYTICS_FILE, 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"\n✅ Analytics saved to {ANALYTICS_FILE}")
    print(f"   Total events detected: {len(shoplifting_events)}")
    print(f"   Session duration: {duration:.2f}s")
    print(f"   Frames processed: {frame_count}")

# ============================================================
# FRAME GENERATION & DETECTION
# ============================================================

def generate_frames():
    """Generate video frames with shoplifting detection"""
    global frame_count, shoplifting_events, current_shoplifting_event, all_confidence_scores
    global shoplifting_detection_start_time, consecutive_shoplifting_frames
    
    frame_skip_counter = 0
    
    while True:
        ret, frame = cap.read()
        
        if not ret:
            break
        
        frame_skip_counter += 1
        
        # Skip frames to reduce processing load
        if frame_skip_counter < FRAME_SKIP:
            continue
        
        frame_skip_counter = 0
        frame_count += 1
        
        # Resize frame if necessary
        if frame.shape[0] > FRAME_HEIGHT or frame.shape[1] > FRAME_WIDTH:
            frame = cv2.resize(frame, (FRAME_WIDTH, FRAME_HEIGHT))
        
        # ============================================================
        # YOLOv8 DETECTION
        # ============================================================
        
        result = model.predict(frame, verbose=False)
        cc_data = np.array(result[0].boxes.data)
        
        status = "✓ Normal"
        shoplifting_detected = False
        max_shoplifting_conf = 0
        
        if len(cc_data) != 0:
            xywh = np.array(result[0].boxes.xywh).astype("int32")
            xyxy = np.array(result[0].boxes.xyxy).astype("int32")
            
            for (x1, y1, _, _), (_, _, w, h), (_, _, _, _, conf, clas) in zip(xyxy, xywh, cc_data):
                # Track confidence scores
                all_confidence_scores.append(float(conf))
                
                # ============================================================
                # CLASS 1: POTENTIAL SHOPLIFTING
                # ============================================================
                
                if clas == 1 and conf >= SHOPLIFTING_CONFIDENCE_THRESHOLD:
                    shoplifting_detected = True
                    max_shoplifting_conf = max(max_shoplifting_conf, float(conf))
                    
                    # Yellow box (monitoring - waiting for duration threshold)
                    cv2.rectangle(frame, (x1, y1), (x1+w, y1+h), (0, 255, 255), 1)
                    text = f"ALERT {np.round(conf*100, 1)}%"
                    cv2.putText(frame, text, (x1+10, y1-10), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, conf_color, 1)
                    
                # ============================================================
                # CLASS 0: NORMAL BEHAVIOR
                # ============================================================
                
                elif clas == 0 and conf >= NORMAL_BEHAVIOR_CONFIDENCE_THRESHOLD:
                    cv2.rectangle(frame, (x1, y1), (x1+w, y1+h), cls0_rect_color, 1)
                    text = f"NORMAL {np.round(conf*100, 1)}%"
                    cv2.putText(frame, text, (x1+10, y1-10), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, conf_color, 1)
        
        # ============================================================
        # DURATION-BASED FILTERING
        # ============================================================
        # Only flag as shoplifting if continuous detection exceeds threshold
        
        if shoplifting_detected:
            if shoplifting_detection_start_time is None:
                # Start tracking detection
                shoplifting_detection_start_time = datetime.now()
                consecutive_shoplifting_frames = 1
            else:
                consecutive_shoplifting_frames += 1
                elapsed_time = (datetime.now() - shoplifting_detection_start_time).total_seconds()
                
                # Check if duration threshold crossed
                if elapsed_time >= MINIMUM_SHOPLIFT_DURATION:
                    # CONFIRMED: Mark as shoplifting with red boxes
                    status = f"🚨 SHOPLIFTING CONFIRMED ({elapsed_time:.1f}s)"
                    
                    # Redraw with red boxes
                    if len(cc_data) != 0:
                        xywh = np.array(result[0].boxes.xywh).astype("int32")
                        xyxy = np.array(result[0].boxes.xyxy).astype("int32")
                        for (x1, y1, _, _), (_, _, w, h), (_, _, _, _, conf, clas) in zip(xyxy, xywh, cc_data):
                            if clas == 1 and conf >= SHOPLIFTING_CONFIDENCE_THRESHOLD:
                                cv2.rectangle(frame, (x1, y1), (x1+w, y1+h), cls1_rect_color, 2)
                    
                    # Track event
                    if current_shoplifting_event is None:
                        current_shoplifting_event = {
                            "start": f"{elapsed_time:.2f}s",
                            "start_frame": frame_count,
                            "max_confidence": max_shoplifting_conf
                        }
                else:
                    # Still monitoring - waiting for duration
                    status = f"⚠️ MONITORING ({elapsed_time:.1f}s, need {MINIMUM_SHOPLIFT_DURATION}s)"
        else:
            # Detection ended
            if shoplifting_detection_start_time is not None:
                elapsed_time = (datetime.now() - shoplifting_detection_start_time).total_seconds()
                
                # Save event if it exceeded duration threshold
                if elapsed_time >= MINIMUM_SHOPLIFT_DURATION:
                    if current_shoplifting_event is not None:
                        current_shoplifting_event["end"] = f"{elapsed_time:.2f}s"
                        current_shoplifting_event["end_frame"] = frame_count
                        current_shoplifting_event["duration"] = elapsed_time
                        shoplifting_events.append(current_shoplifting_event)
                        current_shoplifting_event = None
                
                # Reset tracking
                shoplifting_detection_start_time = None
                consecutive_shoplifting_frames = 0
        
        # ============================================================
        # DISPLAY OVERLAYS
        # ============================================================
        
        # Status message
        cv2.putText(frame, status, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
        
        # Time and frame counter
        elapsed_time = (datetime.now() - start_time).total_seconds()
        time_text = f"Time: {elapsed_time:.1f}s | Frame: {frame_count}"
        cv2.putText(frame, time_text, (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 255, 200), 1)
        
        # Event counter
        event_text = f"Confirmed Events: {len(shoplifting_events)}"
        event_color = (0, 0, 255) if shoplifting_events else (0, 255, 0)
        cv2.putText(frame, event_text, (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.5, event_color, 1)
        
        # Configuration info
        config_text = f"Conf:{SHOPLIFTING_CONFIDENCE_THRESHOLD*100:.0f}% | Min:{MINIMUM_SHOPLIFT_DURATION}s"
        cv2.putText(frame, config_text, (10, frame.shape[0]-10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
        
        # Optimization info
        opt_text = f"[Skip:{FRAME_SKIP} | FPS:{TARGET_FPS} | Q:{JPEG_QUALITY}%]"
        cv2.putText(frame, opt_text, (frame.shape[1]-300, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.35, (100, 200, 255), 1)
        
        # ============================================================
        # ENCODE & STREAM
        # ============================================================
        
        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
        frame = buffer.tobytes()
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

# ============================================================
# FLASK WEB ROUTES
# ============================================================

@app.route('/')
def index():
    """Main dashboard page"""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Shoplifting Detection - DroidCam USB</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
                min-height: 100vh;
                padding: 20px;
            }
            
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: #0f3460;
                border-radius: 15px;
                padding: 30px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.7);
                border: 3px solid #e94560;
            }
            
            h1 {
                color: #fff;
                text-align: center;
                margin-bottom: 10px;
                font-size: 2.5em;
            }
            
            .subtitle {
                text-align: center;
                color: #aaa;
                margin-bottom: 30px;
                font-size: 1.1em;
            }
            
            .video-container {
                position: relative;
                width: 100%;
                background: #1a1a1a;
                border-radius: 10px;
                overflow: hidden;
                border: 3px solid #ff0000;
                margin-bottom: 20px;
            }
            
            .video-container img {
                width: 100%;
                height: auto;
                display: block;
            }
            
            .info-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 20px;
                margin-top: 20px;
            }
            
            .info-box {
                background: #1a1a2e;
                border-left: 5px solid #e94560;
                padding: 20px;
                border-radius: 8px;
                color: #fff;
            }
            
            .info-box h3 {
                color: #e94560;
                margin-bottom: 10px;
            }
            
            .info-box p {
                margin: 8px 0;
                color: #ccc;
                font-size: 0.95em;
            }
            
            .legend {
                background: #1a1a2e;
                border: 2px solid #444;
                padding: 20px;
                border-radius: 8px;
                margin-top: 20px;
            }
            
            .legend h3 {
                color: #e94560;
                margin-bottom: 15px;
            }
            
            .legend-item {
                display: flex;
                align-items: center;
                margin: 10px 0;
                font-size: 0.95em;
            }
            
            .legend-box {
                width: 30px;
                height: 30px;
                border: 3px solid;
                margin-right: 15px;
                border-radius: 3px;
            }
            
            .red-box { border-color: #ff0000; }
            .yellow-box { border-color: #ffff00; }
            .green-box { border-color: #00ff00; }
            
            .status-online {
                color: #00ff00;
                font-weight: bold;
            }
            
            .warning {
                background: rgba(255, 0, 0, 0.1);
                border-left: 5px solid #ff0000;
                padding: 15px;
                border-radius: 5px;
                margin-bottom: 20px;
                color: #ffaaaa;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎥 Live Shoplifting Detection</h1>
            <p class="subtitle">Real-time Detection with DroidCam USB Connection</p>
            
            <div class="warning">
                <strong>⚠️ Important:</strong> Ensure DroidCam app is running on your phone and 
                the Windows DroidCam client shows "Connected" status for optimal performance.
            </div>
            
            <div class="video-container">
                <img src="/video_feed" width="100%">
            </div>
            
            <div class="info-grid">
                <div class="info-box">
                    <h3>📊 Detection Status</h3>
                    <p><strong>Camera:</strong> DroidCam USB Connected</p>
                    <p><strong>Model:</strong> YOLOv8 (Shoplifting Trained)</p>
                    <p><strong>Status:</strong> <span class="status-online">● LIVE</span></p>
                </div>
                
                <div class="info-box">
                    <h3>⚙️ Configuration</h3>
                    <p><strong>Confidence Threshold:</strong> 80%</p>
                    <p><strong>Minimum Duration:</strong> 0.5 seconds</p>
                    <p><strong>Resolution:</strong> 480×360 pixels</p>
                </div>
                
                <div class="info-box">
                    <h3>🔧 Optimization</h3>
                    <p><strong>Frame Skip:</strong> 1 (process all frames)</p>
                    <p><strong>Target FPS:</strong> 15 (stable streaming)</p>
                    <p><strong>JPEG Quality:</strong> 70% (balanced)</p>
                </div>
            </div>
            
            <div class="legend">
                <h3>📖 Visual Legend</h3>
                <div class="legend-item">
                    <div class="legend-box red-box"></div>
                    <span><strong>Red Box:</strong> Shoplifting CONFIRMED (continuous detection ≥ 0.5s)</span>
                </div>
                <div class="legend-item">
                    <div class="legend-box yellow-box"></div>
                    <span><strong>Yellow Box:</strong> ALERT detected (waiting for duration confirmation)</span>
                </div>
                <div class="legend-item">
                    <div class="legend-box green-box"></div>
                    <span><strong>Green Box:</strong> Normal Behavior (≥ 50% confidence)</span>
                </div>
                
                <h3 style="margin-top: 20px; color: #e94560;">📝 How It Works</h3>
                <p style="color: #ccc; margin-top: 10px;">
                    1. System detects potential shoplifting (≥80% confidence)<br>
                    2. Yellow box appears while monitoring duration<br>
                    3. If detection continues for ≥0.5 seconds, red box appears<br>
                    4. Only events lasting ≥0.5s are logged as confirmed incidents
                </p>
            </div>
        </div>
    </body>
    </html>
    '''

@app.route('/video_feed')
def video_feed():
    """Stream video frames with detection overlays"""
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

# ============================================================
# MAIN EXECUTION
# ============================================================

if __name__ == '__main__':
    print("\n" + "="*70)
    print("SHOPLIFTING DETECTION - DROIDCAM USB WEB STREAM")
    print("="*70)
    
    print(f"\n📱 Camera Source: {camera_source}")
    print(f"⏱️  Session Started: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    print(f"\n📱 DroidCam Setup Requirements:")
    print(f"   ✓ DroidCam app installed on Android phone")
    print(f"   ✓ DroidCam Windows Client installed")
    print(f"   ✓ Phone connected via USB cable (or WiFi)")
    print(f"   ✓ USB Debugging enabled on phone")
    print(f"   ✓ DroidCam Client shows 'Connected' status")
    
    print(f"\n⚡ Frame Optimization (for mobile stability):")
    print(f"   - Frame Skip: {FRAME_SKIP} (process every frame)")
    print(f"   - Target FPS: {TARGET_FPS} (lower = less bandwidth)")
    print(f"   - Resolution: {FRAME_WIDTH}×{FRAME_HEIGHT} (reduced from camera)")
    print(f"   - JPEG Quality: {JPEG_QUALITY}% (lower = faster streaming)")
    
    print(f"\n📊 Detection Strategy (Duration-Based Filtering):")
    print(f"   - Confidence Threshold: ≥ {SHOPLIFTING_CONFIDENCE_THRESHOLD*100:.0f}%")
    print(f"   - Minimum Duration: {MINIMUM_SHOPLIFT_DURATION} second(s)")
    print(f"   - Yellow box = Monitoring (< {MINIMUM_SHOPLIFT_DURATION}s)")
    print(f"   - Red box = CONFIRMED (≥ {MINIMUM_SHOPLIFT_DURATION}s)")
    
    print(f"\n🌐 Web Dashboard:")
    print(f"   → Open browser: http://localhost:5000")
    print(f"   → See live detection with overlays")
    print(f"   → Monitor event counter in real-time")
    
    print(f"\n📊 Analytics:")
    print(f"   → Saved to: {ANALYTICS_FILE}")
    print(f"   → Saved when server stops (Ctrl+C)")
    
    print("\n" + "="*70 + "\n")
    
    try:
        app.run(debug=False, host='127.0.0.1', port=5000, threaded=True)
    except KeyboardInterrupt:
        print("\n\nShutting down... Saving analytics.")
        save_analytics_to_json()
    finally:
        save_analytics_to_json()


def save_analytics_to_json():
    """Save analytics session to JSON file with append mode"""
    global shoplifting_events, all_confidence_scores, frame_count
    
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    fps = frame_count / duration if duration > 0 else 0
    
    # Prepare analysis record
    analysis = {
        "timestamp": start_time.isoformat(),
        "video_file": camera_source,
        "session_start": start_time.isoformat(),
        "session_end": end_time.isoformat(),
        "verdict": "SHOPLIFTING DETECTED" if shoplifting_events else "NO SHOPLIFTING",
        "confidence_scores": {
            "average": float(np.mean(all_confidence_scores)) if all_confidence_scores else 0,
            "maximum": float(np.max(all_confidence_scores)) if all_confidence_scores else 0,
            "total_frames": len(all_confidence_scores)
        },
        "shoplifting_events": [
            {
                "event_number": idx + 1,
                "start_time": event["start"],
                "end_time": event["end"],
                "duration_seconds": event["duration"],
                "max_confidence": event["max_confidence"]
            }
            for idx, event in enumerate(shoplifting_events)
        ],
        "video_stats": {
            "total_frames": frame_count,
            "duration_seconds": duration,
            "fps": fps
        }
    }
    
    # Load existing analytics or create new
    if os.path.exists(ANALYTICS_FILE):
        try:
            with open(ANALYTICS_FILE, 'r') as f:
                data = json.load(f)
        except:
            data = {"analyses": []}
    else:
        data = {"analyses": []}
    
    # Append new analysis
    data["analyses"].append(analysis)
    
    # Save to JSON
    with open(ANALYTICS_FILE, 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"\n✅ Analytics saved to {ANALYTICS_FILE}")
    print(f"   Total events detected: {len(shoplifting_events)}")
    print(f"   Session duration: {duration:.2f}s")
    print(f"   Frames processed: {frame_count}")

def generate_frames():
    """Generate video frames with shoplifting detection"""
    global frame_count, shoplifting_events, current_shoplifting_event, all_confidence_scores
    global shoplifting_detection_start_time, consecutive_shoplifting_frames
    
    frame_skip_counter = 0
    
    while True:
        ret, frame = cap.read()
        
        if not ret:
            break
        
        frame_skip_counter += 1
        
        # Skip frames to reduce processing load and frame loss
        if frame_skip_counter < FRAME_SKIP:
            continue
        
        frame_skip_counter = 0
        frame_count += 1
        
        # Resize frame if it's too large
        if frame.shape[0] > FRAME_HEIGHT or frame.shape[1] > FRAME_WIDTH:
            frame = cv2.resize(frame, (FRAME_WIDTH, FRAME_HEIGHT))
        
        # Run detection
        result = model.predict(frame, verbose=False)
        cc_data = np.array(result[0].boxes.data)
        
        status = "✓ Normal"
        shoplifting_detected = False
        max_shoplifting_conf = 0
        
        if len(cc_data) != 0:
            xywh = np.array(result[0].boxes.xywh).astype("int32")
            xyxy = np.array(result[0].boxes.xyxy).astype("int32")
            
            for (x1, y1, _, _), (_, _, w, h), (_,_,_,_,conf,clas) in zip(xyxy, xywh, cc_data):
                # Track confidence scores
                all_confidence_scores.append(float(conf))
                
                # Check if model detects shoplifting behavior
                if clas == 1 and conf >= SHOPLIFTING_CONFIDENCE_THRESHOLD:  # Potential shoplifting
                    shoplifting_detected = True
                    max_shoplifting_conf = max(max_shoplifting_conf, float(conf))
                    
                    # Draw yellow box (not red yet - waiting for duration threshold)
                    cv2.rectangle(frame, (x1, y1), (x1+w, y1+h), (0, 255, 255), 1)
                    text = f"ALERT {np.round(conf*100, 1)}%"
                    cv2.putText(frame, text, (x1+10, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, conf_color, 1)
                    
                elif clas == 0 and conf >= NORMAL_BEHAVIOR_CONFIDENCE_THRESHOLD:  # Normal behavior
                    cv2.rectangle(frame, (x1, y1), (x1+w, y1+h), cls0_rect_color, 1)
                    text = f"NORMAL {np.round(conf*100, 1)}%"
                    cv2.putText(frame, text, (x1+10, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, conf_color, 1)
        
        # DURATION-BASED FILTERING
        # Only mark as shoplifting if continuous detection lasts beyond threshold
        if shoplifting_detected:
            if shoplifting_detection_start_time is None:
                # Start tracking shoplifting detection
                shoplifting_detection_start_time = datetime.now()
                consecutive_shoplifting_frames = 1
            else:
                consecutive_shoplifting_frames += 1
                elapsed_time = (datetime.now() - shoplifting_detection_start_time).total_seconds()
                
                # Check if duration threshold crossed
                if elapsed_time >= MINIMUM_SHOPLIFT_DURATION:
                    # NOW mark as confirmed shoplifting (show red box)
                    status = f"🚨 SHOPLIFTING CONFIRMED ({elapsed_time:.1f}s)"
                    
                    # Redraw with red boxes to indicate confirmed detection
                    if len(cc_data) != 0:
                        xywh = np.array(result[0].boxes.xywh).astype("int32")
                        xyxy = np.array(result[0].boxes.xyxy).astype("int32")
                        for (x1, y1, _, _), (_, _, w, h), (_,_,_,_,conf,clas) in zip(xyxy, xywh, cc_data):
                            if clas == 1 and conf >= SHOPLIFTING_CONFIDENCE_THRESHOLD:
                                cv2.rectangle(frame, (x1, y1), (x1+w, y1+h), cls1_rect_color, 2)  # RED box
                    
                    # Start tracking event (if not already)
                    if current_shoplifting_event is None:
                        current_shoplifting_event = {
                            "start": f"{elapsed_time:.2f}s",
                            "start_frame": frame_count,
                            "max_confidence": max_shoplifting_conf
                        }
                else:
                    # Still waiting for duration threshold
                    status = f"⚠️ MONITORING ({elapsed_time:.1f}s, need {MINIMUM_SHOPLIFT_DURATION}s)"
        else:
            # Shoplifting detection ended
            if shoplifting_detection_start_time is not None:
                elapsed_time = (datetime.now() - shoplifting_detection_start_time).total_seconds()
                
                # Only save event if it exceeded duration threshold
                if elapsed_time >= MINIMUM_SHOPLIFT_DURATION:
                    if current_shoplifting_event is not None:
                        current_shoplifting_event["end"] = f"{elapsed_time:.2f}s"
                        current_shoplifting_event["end_frame"] = frame_count
                        current_shoplifting_event["duration"] = elapsed_time
                        shoplifting_events.append(current_shoplifting_event)
                        current_shoplifting_event = None
                
                # Reset detection tracking
                shoplifting_detection_start_time = None
                consecutive_shoplifting_frames = 0
        
        # Display status
        cv2.putText(frame, status, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
        
        # Display elapsed time and frame counter
        elapsed_time = (datetime.now() - start_time).total_seconds()
        time_text = f"Time: {elapsed_time:.1f}s | Frame: {frame_count}"
        cv2.putText(frame, time_text, (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 255, 200), 1)
        
        # Display event counter
        event_text = f"Confirmed Events: {len(shoplifting_events)}"
        cv2.putText(frame, event_text, (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255) if shoplifting_events else (0, 255, 0), 1)
        
        # Display threshold and duration info
        info_text = f"Conf:{SHOPLIFTING_CONFIDENCE_THRESHOLD*100:.0f}% | Min Duration:{MINIMUM_SHOPLIFT_DURATION}s"
        cv2.putText(frame, info_text, (10, frame.shape[0]-10), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
        
        # Display optimization info
        opt_text = f"[Skip:{FRAME_SKIP} | FPS:{TARGET_FPS} | Q:{JPEG_QUALITY}%]"
        cv2.putText(frame, opt_text, (frame.shape[1]-300, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (100, 200, 255), 1)
        
        # Encode frame to JPEG with optimized quality
        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
        frame = buffer.tobytes()
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/')
def index():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Live Shoplifting Detection</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                margin: 0;
                background: #1a1a1a;
            }
            .container {
                text-align: center;
                background: #2a2a2a;
                padding: 20px;
                border-radius: 10px;
                box-shadow: 0 0 20px rgba(0,0,0,0.5);
            }
            h1 {
                color: #fff;
                margin-top: 0;
            }
            img {
                max-width: 90vw;
                max-height: 90vh;
                border: 3px solid #ff0000;
                border-radius: 5px;
            }
            .info {
                color: #0f0;
                margin-top: 10px;
                font-size: 14px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎥 Live Shoplifting Detection - DroidCam USB</h1>
            <img src="/video_feed" width="100%">
            <div class="info">
                <p>🔴 Red Box = Shoplifting CONFIRMED (continuous for ≥0.5 seconds)</p>
                <p>🟡 Yellow Box = ALERT (potential shoplifting, waiting for duration)</p>
                <p>🟢 Green Box = Normal Behavior (≥50% confidence)</p>
                <p>Only events lasting 0.5+ seconds are flagged as shoplifting</p>
            </div>
        </div>
    </body>
    </html>
    '''

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    print("\n" + "="*70)
    print("SHOPLIFTING DETECTION - LIVE DROIDCAM USB FEED (WEB)")
    print("="*70)
    print(f"\n📱 Camera Source: {camera_source}")
    print(f"⏱️  Session Started: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    print(f"\n📱 DroidCam USB Configuration:")
    print(f"   - DroidCam Client must be installed on Windows")
    print(f"   - DroidCam app must be running on phone")
    print(f"   - Phone connected via USB cable")
    print(f"   - Make sure DroidCam shows 'Connected' status")
    
    print(f"\n⚡ Frame Optimization Settings (to reduce frame loss):")
    print(f"   - Frame Skip: {FRAME_SKIP} (process every {FRAME_SKIP}th frame)")
    print(f"   - Target FPS: {TARGET_FPS} (lower = less bandwidth)")
    print(f"   - Resolution: {FRAME_WIDTH}x{FRAME_HEIGHT} (lower = less bandwidth)")
    print(f"   - JPEG Quality: {JPEG_QUALITY}% (lower = less data, faster streaming)")
    
    print(f"\n📊 Detection Strategy - DURATION-BASED FILTERING:")
    print(f"   - Confidence Threshold: ≥ {SHOPLIFTING_CONFIDENCE_THRESHOLD*100:.0f}%")
    print(f"   - Minimum Duration: {MINIMUM_SHOPLIFT_DURATION} seconds")
    print(f"   - Only continuous detections lasting {MINIMUM_SHOPLIFT_DURATION}+ seconds are flagged")
    print(f"   - Yellow box = Monitoring (waiting for duration threshold)")
    print(f"   - Red box = CONFIRMED (duration threshold exceeded)")
    
    print("\n🌐 Open your browser and go to: http://localhost:5000")
    print("\n📹 You should see:")
    print("   - Live DroidCam USB feed with elapsed time counter")
    print("   - Red boxes = Shoplifting detected (high confidence)")
    print("   - Real-time frame and event counters")
    print("\n⚠️  Analytics will be saved when the Flask server stops.")
    print("\n" + "="*70 + "\n")
    
    try:
        app.run(debug=False, host='127.0.0.1', port=5000)
    except KeyboardInterrupt:
        print("\n\nShutting down... Saving analytics.")
        save_analytics_to_json()
    finally:
        save_analytics_to_json()
