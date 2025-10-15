"""
Configuration settings for the Golf Ball Tracker project.

This module contains all configuration parameters used throughout the application,
including video processing settings, detection thresholds, and directory paths.
"""

import os
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Video Processing Settings
VIDEO_FPS = 240  # Frames per second for video processing
IMPACT_WINDOW_SECONDS = 1.0  # Time window around ball impact to analyze

# Ball Detection Parameters
MIN_BALL_RADIUS_PIXELS = 5  # Minimum expected ball radius in pixels
MAX_BALL_RADIUS_PIXELS = 30  # Maximum expected ball radius in pixels
DETECTION_CONFIDENCE_THRESHOLD = 0.7  # Minimum confidence score for ball detection

# Data Directory Paths
DATA_DIR = PROJECT_ROOT / 'data'
VIDEOS_DIR = DATA_DIR / 'videos'
TRACKMAN_DIR = DATA_DIR / 'trackman'
RESULTS_DIR = DATA_DIR / 'results'
TRAINING_DIR = DATA_DIR / 'training'
TRAINING_IMAGES_DIR = TRAINING_DIR / 'images'
TRAINING_LABELS_DIR = TRAINING_DIR / 'labels'

# Model Directory Paths
MODELS_DIR = PROJECT_ROOT / 'models'

# Ensure directories exist
for directory in [DATA_DIR, VIDEOS_DIR, TRACKMAN_DIR, RESULTS_DIR, 
                  TRAINING_DIR, TRAINING_IMAGES_DIR, TRAINING_LABELS_DIR, MODELS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# YOLO Model Settings
YOLO_MODEL_PATH = MODELS_DIR / 'golf_ball_detector.pt'
YOLO_INPUT_SIZE = 640  # Input image size for YOLO model

# Trajectory Analysis Settings
GRAVITY = 9.81  # Gravitational acceleration (m/s²)
PIXEL_TO_METER_RATIO = 0.01  # Conversion ratio (to be calibrated)

# Visualization Settings
VISUALIZATION_ENABLED = True
SAVE_ANNOTATED_VIDEO = True
