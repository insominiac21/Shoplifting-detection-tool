"""
Configuration Parameters for Shoplifting Detection System
=========================================================

This module contains all configurable parameters for the shoplifting detection
system, including UI settings, color configurations, and display options.

All colors are in BGR format (OpenCV standard), not RGB.
"""

# ============================================================
# DISPLAY CONFIGURATION
# ============================================================

# Display window width (height auto-scales to maintain aspect ratio)
WIDTH = 500

# Window title for OpenCV display (USB camera mode)
frame_name = "Shoplifting Detection"

# ============================================================
# STATUS MESSAGES
# ============================================================

# Status message during system startup
start_status = "Loading..."

# Status message when shoplifting behavior is detected
shoplifting_status = "Shoplifting"

# Status message when normal behavior is detected
not_shoplifting_status = "Not Shoplifting"

# ============================================================
# COLOR CONFIGURATION (BGR Format - OpenCV Standard)
# ============================================================
# 
# OpenCV uses BGR (Blue, Green, Red) not RGB.
# Format: (Blue, Green, Red) with values 0-255
# 
# Examples:
# Red:    (0, 0, 255)       - Blue:0, Green:0, Red:255
# Green:  (0, 255, 0)       - Blue:0, Green:255, Red:0
# Blue:   (255, 0, 0)       - Blue:255, Green:0, Red:0
# Yellow: (0, 255, 255)     - Blue:0, Green:255, Red:255
# Cyan:   (255, 255, 0)     - Blue:255, Green:255, Red:0
# 

# Bounding box color for Class 0 (Normal Behavior)
# Yellow: (0, 255, 255) = (Blue:0, Green:255, Red:255)
cls0_rect_color = (0, 255, 255)

# Bounding box color for Class 1 (Shoplifting Behavior)
# Green: (0, 255, 0) = (Blue:0, Green:255, Red:0)
cls1_rect_color = (0, 255, 0)

# Color for confidence score text display
# Cyan: (255, 255, 0) = (Blue:255, Green:255, Red:0)
conf_color = (255, 255, 0)

# Color for status message text
# Red: (0, 0, 255) = (Blue:0, Green:0, Red:255)
status_color = (0, 0, 255)

# ============================================================
# INPUT CONFIGURATION
# ============================================================

# Key to quit the application (used in USB camera mode)
quit_key = 'q'

# ============================================================
# ADVANCED SETTINGS
# ============================================================
# These can be modified for fine-tuning detection behavior

# Font used for text overlays
FONT_FACE = __import__('cv2').FONT_HERSHEY_SIMPLEX

# Font size for status messages
FONT_SIZE_LARGE = 0.7

# Font size for metadata (confidence, frame count, etc.)
FONT_SIZE_SMALL = 0.5

# Font thickness for text overlay
FONT_THICKNESS = 2

# ============================================================
# NOTES
# ============================================================
# 
# To change detection sensitivity, modify these in the main scripts:
#   - SHOPLIFTING_CONFIDENCE_THRESHOLD (default: 0.80)
#   - NORMAL_BEHAVIOR_CONFIDENCE_THRESHOLD (default: 0.50)
#   - MINIMUM_SHOPLIFT_DURATION (default: 0.5 seconds)
# 
# To change frame processing settings, modify:
#   - FRAME_SKIP (process every Nth frame)
#   - TARGET_FPS (target frames per second)
#   - JPEG_QUALITY (JPEG compression quality)
#   - FRAME_WIDTH, FRAME_HEIGHT (resolution)
#