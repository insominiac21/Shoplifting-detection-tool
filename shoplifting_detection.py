"""
Shoplifting Detection System - USB Camera Mode
==============================================

This script performs real-time shoplifting detection using a USB camera.
Ideal for fixed installations in retail environments.

Usage:
    python shoplifting_detection.py

Features:
    - Real-time USB camera detection
    - YOLOv8 model-based prediction
    - Confidence score filtering
    - Event logging and analytics
    - Local file storage

References:
    - YOLOv8: https://docs.ultralytics.com/
    - Paper: Shoplifting Detection Using YOLOv8 (IJIRT 188398)
    - https://ijirt.org/publishedpaper/IJIRT188398_PAPER.pdf

Author: Hackwise IIM Indore
Date: January 2025
"""

from ultralytics import YOLO
import numpy as np
import imutils
import cv2
import os
import json
from datetime import datetime

# Import configuration parameters
from config.parameters import (
    WIDTH,
    start_status,
    shoplifting_status,
    not_shoplifting_status,
    cls0_rect_color,
    cls1_rect_color,
    conf_color,
    status_color,
    quit_key,
    frame_name
)

# ============================================================
# CAMERA INITIALIZATION
# ============================================================

print("\n" + "="*70)
print("SHOPLIFTING DETECTION - USB CAMERA")
print("="*70)
print("Searching for USB camera...\n")

# Auto-detect USB camera
camera_index = None
for idx in range(10):
    cap = cv2.VideoCapture(idx)
    if cap.isOpened():
        ret, test_frame = cap.read()
        if ret:
            print(f"✓ Found camera at index {idx}")
            camera_index = idx
            break
    cap.release()

if camera_index is None:
    print("✗ No USB camera found!")
    print("\nTroubleshooting:")
    print("  1. Check camera is properly connected")
    print("  2. Verify camera drivers are installed")
    print("  3. Try different USB ports")
    exit(1)

# Initialize camera capture
cap = cv2.VideoCapture(camera_index)
fps = 30
writer = None

# Load pre-trained YOLOv8 model
print("\nLoading YOLOv8 model...", end=" ")
try:
    mymodel = YOLO(r"configs\shoplifting_wights.pt")
    print("✓")
except Exception as e:
    print(f"✗\nError: {e}")
    print("Ensure 'configs/shoplifting_wights.pt' exists")
    exit(1)

# Configure camera properties
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, fps)

print(f"Press '{quit_key}' to stop the live feed")
print("="*70 + "\n")

# ============================================================
# TRACKING VARIABLES
# ============================================================

frame_count = 0
shoplifting_detections = []          # Store shoplifting event sequences
shoplifting_confidences = []          # Confidence scores for shoplifting detections
not_shoplifting_detections = []       # Confidence scores for normal behavior
current_shoplifting_start = None      # Timestamp when current shoplifting sequence started
in_shoplifting_sequence = False       # Flag for ongoing shoplifting detection

# ============================================================
# MAIN DETECTION LOOP
# ============================================================

while True:
    ret, frame = cap.read()

    if not ret:
        break
    
    frame_count += 1
    current_time = frame_count / fps if fps > 0 else 0
    
    # Resize frame for display and processing
    frame = imutils.resize(frame, width=WIDTH)
    
    # YOLOv8 prediction
    result = mymodel.predict(frame)
    cc_data = np.array(result[0].boxes.data)
    
    frame_has_shoplifting = False

    # ============================================================
    # PROCESS DETECTIONS
    # ============================================================

    if len(cc_data) != 0:
        # Extract bounding box coordinates and class information
        xywh = np.array(result[0].boxes.xywh).astype("int32")
        xyxy = np.array(result[0].boxes.xyxy).astype("int32")
        
        for (x1, y1, _, _), (_, _, w, h), (_, _, _, _, conf, clas) in zip(xyxy, xywh, cc_data):
            person = frame[y1:y1+h, x1:x1+w]
            status = start_status
            
            # Class 1: Shoplifting Behavior
            if clas == 1:
                cv2.rectangle(frame, (x1, y1), (x1+w, y1+h), cls1_rect_color, 2)
                
                # Draw confidence indicator
                half_w = w / 2
                half_h = h / 2
                x = int(half_w + x1)
                cv2.circle(frame, (x, y1), 6, (0, 0, 255), 8)

                text = "{}%".format(np.round(conf * 100, 2))
                cv2.putText(frame, text, (x1 + 10, y1 - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, conf_color, 2)
                status = shoplifting_status
                
                # Track shoplifting detection
                frame_has_shoplifting = True
                shoplifting_confidences.append(float(conf))
                
            # Class 0: Normal Shopping Behavior
            elif clas == 0 and conf > 0.8:
                cv2.rectangle(frame, (x1, y1), (x1+w, y1+h), cls0_rect_color, 1)
                text = "{}%".format(np.round(conf * 100, 2))
                cv2.putText(frame, text, (x1 + 10, y1 - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, conf_color, 2)
                status = not_shoplifting_status
                not_shoplifting_detections.append(float(conf))
        
        # Display detection status on frame
        cv2.putText(frame, status, (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)

    # ============================================================
    # TRACK SHOPLIFTING SEQUENCES
    # ============================================================

    if frame_has_shoplifting:
        if not in_shoplifting_sequence:
            current_shoplifting_start = current_time
            in_shoplifting_sequence = True
    else:
        if in_shoplifting_sequence:
            # End of shoplifting sequence
            shoplifting_detections.append({
                'start_time': current_shoplifting_start,
                'end_time': current_time,
                'duration': current_time - current_shoplifting_start
            })
            in_shoplifting_sequence = False
            current_shoplifting_start = None

    # ============================================================
    # DISPLAY LIVE FEED
    # ============================================================

    try:
        cv2.imshow(frame_name, frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord(quit_key) or key == ord('q'):
            print("\n[INFO] Stopping live feed...")
            break
    except cv2.error:
        # Display error, continue processing
        pass

# Handle case where shoplifting sequence extends to end of video
if in_shoplifting_sequence:
    shoplifting_detections.append({
        'start_time': current_shoplifting_start,
        'end_time': current_time,
        'duration': current_time - current_shoplifting_start
    })

cap.release()
try:
    cv2.destroyAllWindows()
except cv2.error:
    pass

# ============================================================
# GENERATE ANALYSIS REPORT
# ============================================================

print("\n" + "="*70)
print("SHOPLIFTING DETECTION ANALYSIS REPORT")
print("="*70)

if len(shoplifting_confidences) > 0:
    avg_shoplifting_conf = np.mean(shoplifting_confidences)
    max_shoplifting_conf = np.max(shoplifting_confidences)
    total_shoplifting_frames = len(shoplifting_confidences)
    
    print(f"\nFINAL VERDICT: SHOPLIFTING DETECTED ✓")
    print(f"\nConfidence Scores:")
    print(f"  - Average Confidence: {avg_shoplifting_conf*100:.2f}%")
    print(f"  - Maximum Confidence: {max_shoplifting_conf*100:.2f}%")
    print(f"  - Total Shoplifting Frames: {total_shoplifting_frames}")
    print(f"\nShoplifting Events:")
    
    for i, event in enumerate(shoplifting_detections, 1):
        start_min = int(event['start_time'] // 60)
        start_sec = int(event['start_time'] % 60)
        end_min = int(event['end_time'] // 60)
        end_sec = int(event['end_time'] % 60)
        print(f"  Event {i}:")
        print(f"    - Start Time: {start_min:02d}:{start_sec:02d}")
        print(f"    - End Time: {end_min:02d}:{end_sec:02d}")
        print(f"    - Duration: {event['duration']:.2f}s")
else:
    print(f"\nFINAL VERDICT: NO SHOPLIFTING DETECTED ✗")
    print(f"\nNo suspicious activity was detected in the video.")

print(f"\nVideo Stats:")
print(f"  - Total Frames Processed: {frame_count}")
print(f"  - Video Duration: {int(current_time // 60):02d}:{int(current_time % 60):02d}")
print("="*70 + "\n")

# ============================================================
# SAVE ANALYTICS TO JSON
# ============================================================

analytics_file = "analytics.json"
timestamp = datetime.now().isoformat()
video_name = "USB Camera Feed"

# Prepare current analysis data
current_analysis = {
    "timestamp": timestamp,
    "video_file": video_name,
    "input_type": "USB Camera",
    "verdict": "SHOPLIFTING DETECTED" if len(shoplifting_confidences) > 0 else "NO SHOPLIFTING DETECTED",
    "confidence_scores": {
        "average": float(np.mean(shoplifting_confidences)) * 100 if len(shoplifting_confidences) > 0 else 0,
        "maximum": float(np.max(shoplifting_confidences)) * 100 if len(shoplifting_confidences) > 0 else 0,
        "total_frames": len(shoplifting_confidences)
    },
    "shoplifting_events": [
        {
            "event_number": i,
            "start_time": f"{int(event['start_time'] // 60):02d}:{int(event['start_time'] % 60):02d}",
            "end_time": f"{int(event['end_time'] // 60):02d}:{int(event['end_time'] % 60):02d}",
            "duration_seconds": round(event['duration'], 2),
            "start_seconds": round(event['start_time'], 2),
            "end_seconds": round(event['end_time'], 2)
        }
        for i, event in enumerate(shoplifting_detections, 1)
    ],
    "video_stats": {
        "total_frames": frame_count,
        "duration": f"{int(current_time // 60):02d}:{int(current_time % 60):02d}",
        "duration_seconds": round(current_time, 2),
        "fps": fps
    }
}

# Load existing analytics or create new
if os.path.exists(analytics_file):
    with open(analytics_file, 'r') as f:
        analytics_data = json.load(f)
else:
    analytics_data = {"analyses": []}

# Append current analysis
analytics_data["analyses"].append(current_analysis)

# Save updated analytics
with open(analytics_file, 'w') as f:
    json.dump(analytics_data, f, indent=2)

print(f"✓ Analytics saved to '{analytics_file}'")


# Tracking variables
frame_count = 0
shoplifting_detections = []
shoplifting_confidences = []
not_shoplifting_detections = []
current_shoplifting_start = None
in_shoplifting_sequence = False

while True:
    
    ret, frame = cap.read()

    if not ret:
        break
    
    frame_count += 1
    current_time = frame_count / fps if fps > 0 else 0
    
    frame = imutils.resize(frame, width=WIDTH)
    
    result=mymodel.predict(frame)
    cc_data=np.array(result[0].boxes.data)
    
    frame_has_shoplifting = False

    if len(cc_data) != 0:
                xywh=np.array(result[0].boxes.xywh).astype("int32")
                xyxy=np.array(result[0].boxes.xyxy).astype("int32")
                
                for (x1, y1, _, _), (_, _, w, h), (_,_,_,_,conf,clas) in zip(xyxy, xywh,cc_data):
                            person = frame[y1:y1+h,x1:x1+w]
                            status=start_status
                            if clas==1:
                                    cv2.rectangle(frame,(x1,y1),(x1+w,y1+h),cls1_rect_color,2)
                                    half_w=w/2
                                    half_h=h/2
                                    x=int(half_w+x1)
                                    cv2.circle(frame, (x, y1), 6, (0, 0, 255), 8)

                                    text = "{}%".format(np.round(conf*100,2))
                                    cv2.putText(frame, text, (x1+10,y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5,conf_color, 2)
                                    status=shoplifting_status
                                    
                                    # Track shoplifting detection
                                    frame_has_shoplifting = True
                                    shoplifting_confidences.append(float(conf))
                                    
                            elif clas==0 and conf>0.8:
                                    cv2.rectangle(frame,(x1,y1),(x1+w,y1+h),cls0_rect_color,1)
                                    text = "{}%".format(np.round(conf*100,2))
                                    cv2.putText(frame, text, (x1+10,y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5,conf_color, 2)
                                    status=not_shoplifting_status
                                    not_shoplifting_detections.append(float(conf))
                
                cv2.putText(frame, status, (10,20), cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)

    # Track shoplifting sequences
    if frame_has_shoplifting:
        if not in_shoplifting_sequence:
            current_shoplifting_start = current_time
            in_shoplifting_sequence = True
    else:
        if in_shoplifting_sequence:
            shoplifting_detections.append({
                'start_time': current_shoplifting_start,
                'end_time': current_time,
                'duration': current_time - current_shoplifting_start
            })
            in_shoplifting_sequence = False
            current_shoplifting_start = None

    # Display live feed
    try:
        cv2.imshow(frame_name, frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord(quit_key) or key == ord('q'):
            print("\n[INFO] Stopping live feed...")
            break
    except cv2.error:
        # Display error, continue processing
        pass

# Handle case where shoplifting sequence extends to end of video
if in_shoplifting_sequence:
    shoplifting_detections.append({
        'start_time': current_shoplifting_start,
        'end_time': current_time,
        'duration': current_time - current_shoplifting_start
    })

cap.release()
try:
    cv2.destroyAllWindows()
except cv2.error:
    pass

# Generate final report
print("\n" + "="*70)
print("SHOPLIFTING DETECTION ANALYSIS REPORT")
print("="*70)

if len(shoplifting_confidences) > 0:
    avg_shoplifting_conf = np.mean(shoplifting_confidences)
    max_shoplifting_conf = np.max(shoplifting_confidences)
    total_shoplifting_frames = len(shoplifting_confidences)
    
    print(f"\nFINAL VERDICT: SHOPLIFTING DETECTED ✓")
    print(f"\nConfidence Scores:")
    print(f"  - Average Confidence: {avg_shoplifting_conf*100:.2f}%")
    print(f"  - Maximum Confidence: {max_shoplifting_conf*100:.2f}%")
    print(f"  - Total Shoplifting Frames: {total_shoplifting_frames}")
    print(f"\nShoplifting Events:")
    for i, event in enumerate(shoplifting_detections, 1):
        start_min = int(event['start_time'] // 60)
        start_sec = int(event['start_time'] % 60)
        end_min = int(event['end_time'] // 60)
        end_sec = int(event['end_time'] % 60)
        print(f"  Event {i}:")
        print(f"    - Start Time: {start_min:02d}:{start_sec:02d}")
        print(f"    - End Time: {end_min:02d}:{end_sec:02d}")
        print(f"    - Duration: {event['duration']:.2f}s")
else:
    print(f"\nFINAL VERDICT: NO SHOPLIFTING DETECTED ✗")
    print(f"\nNo suspicious activity was detected in the video.")

print(f"\nVideo Stats:")
print(f"  - Total Frames Processed: {frame_count}")
print(f"  - Video Duration: {int(current_time // 60):02d}:{int(current_time % 60):02d}")
print("="*70 + "\n")

# Save analytics to JSON
analytics_file = "analytics.json"
timestamp = datetime.now().isoformat()
video_name = "Webcam Feed"

# Prepare current analysis data
current_analysis = {
    "timestamp": timestamp,
    "video_file": video_name,
    "verdict": "SHOPLIFTING DETECTED" if len(shoplifting_confidences) > 0 else "NO SHOPLIFTING DETECTED",
    "confidence_scores": {
        "average": float(np.mean(shoplifting_confidences)) * 100 if len(shoplifting_confidences) > 0 else 0,
        "maximum": float(np.max(shoplifting_confidences)) * 100 if len(shoplifting_confidences) > 0 else 0,
        "total_frames": len(shoplifting_confidences)
    },
    "shoplifting_events": [
        {
            "event_number": i,
            "start_time": f"{int(event['start_time'] // 60):02d}:{int(event['start_time'] % 60):02d}",
            "end_time": f"{int(event['end_time'] // 60):02d}:{int(event['end_time'] % 60):02d}",
            "duration_seconds": round(event['duration'], 2),
            "start_seconds": round(event['start_time'], 2),
            "end_seconds": round(event['end_time'], 2)
        }
        for i, event in enumerate(shoplifting_detections, 1)
    ],
    "video_stats": {
        "total_frames": frame_count,
        "duration": f"{int(current_time // 60):02d}:{int(current_time % 60):02d}",
        "duration_seconds": round(current_time, 2),
        "fps": fps
    }
}

# Load existing analytics or create new
if os.path.exists(analytics_file):
    with open(analytics_file, 'r') as f:
        analytics_data = json.load(f)
else:
    analytics_data = {"analyses": []}

# Append current analysis
analytics_data["analyses"].append(current_analysis)

# Save updated analytics
with open(analytics_file, 'w') as f:
    json.dump(analytics_data, f, indent=2)

print(f"✓ Analytics saved to '{analytics_file}'")
