"""
Ball Detector Module

This module implements golf ball detection using traditional CV and YOLO.
It processes video frames to identify and locate golf balls with confidence scores.
"""

import cv2
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config.settings import (
    DETECTION_CONFIDENCE_THRESHOLD,
    MIN_BALL_RADIUS_PIXELS,
    MAX_BALL_RADIUS_PIXELS,
    YOLO_MODEL_PATH
)


class BallDetector:
    """
    Detects golf balls in video frames using traditional CV and YOLO.
    
    This class provides methods for loading a trained YOLO model and detecting
    golf balls in individual frames or sequences of frames.
    
    Attributes:
        model: YOLO model for ball detection
        confidence_threshold (float): Minimum confidence score for detections
    """
    
    def __init__(self, model_path: str = None, confidence_threshold: float = DETECTION_CONFIDENCE_THRESHOLD):
        """
        Initialize the BallDetector.
        
        Args:
            model_path: Path to trained YOLO model (uses default if None)
            confidence_threshold: Minimum confidence score for valid detections
        """
        self.model_path = model_path or YOLO_MODEL_PATH
        self.confidence_threshold = confidence_threshold
        self.model = None
    
    def load_model(self):
        """
        Load the YOLO model for ball detection.
        
        This method loads a pre-trained YOLO model for golf ball detection.
        """
        try:
            from ultralytics import YOLO
            if Path(self.model_path).exists():
                self.model = YOLO(str(self.model_path))
                print(f"YOLO model loaded from {self.model_path}")
            else:
                print(f"YOLO model not found at {self.model_path}, using traditional CV detection only")
        except Exception as e:
            print(f"Error loading YOLO model: {e}")
            print("Falling back to traditional CV detection")
    
    def detect_in_frame(self, frame: np.ndarray) -> List[Dict]:
        """
        Detect golf balls in a single frame using traditional CV.
        
        Args:
            frame: Input frame as numpy array
            
        Returns:
            List of detection dictionaries containing:
                - x, y: Center coordinates
                - radius: Radius of detected ball
                - confidence: Detection confidence score
        """
        detections = []
        
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Apply Gaussian blur to reduce noise
            blurred = cv2.GaussianBlur(gray, (9, 9), 2)
            
            # Detect circles using HoughCircles
            circles = cv2.HoughCircles(
                blurred,
                cv2.HOUGH_GRADIENT,
                dp=1,
                minDist=30,
                param1=50,
                param2=30,
                minRadius=MIN_BALL_RADIUS_PIXELS,
                maxRadius=MAX_BALL_RADIUS_PIXELS
            )
            
            if circles is not None:
                circles = np.uint16(np.around(circles))
                
                # Convert to HSV for color filtering
                hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
                
                for circle in circles[0, :]:
                    x, y, radius = int(circle[0]), int(circle[1]), int(circle[2])
                    
                    # Extract region around detected circle
                    y1 = max(0, y - radius)
                    y2 = min(frame.shape[0], y + radius)
                    x1 = max(0, x - radius)
                    x2 = min(frame.shape[1], x + radius)
                    
                    if y2 > y1 and x2 > x1:
                        roi = hsv[y1:y2, x1:x2]
                        
                        # Check for white color (typical golf ball)
                        white_mask = cv2.inRange(roi, (0, 0, 200), (180, 30, 255))
                        white_ratio = np.sum(white_mask > 0) / (roi.shape[0] * roi.shape[1])
                        
                        # Check for yellow color (some golf balls)
                        yellow_mask = cv2.inRange(roi, (20, 100, 100), (30, 255, 255))
                        yellow_ratio = np.sum(yellow_mask > 0) / (roi.shape[0] * roi.shape[1])
                        
                        # Calculate confidence based on color match
                        color_confidence = max(white_ratio, yellow_ratio)
                        
                        # Only include if color confidence is reasonable
                        if color_confidence > 0.2:
                            confidence = min(0.9, 0.5 + color_confidence)
                            
                            detections.append({
                                'x': x,
                                'y': y,
                                'radius': radius,
                                'confidence': confidence
                            })
        
        except Exception as e:
            print(f"Error in detect_in_frame: {e}")
        
        return detections
    
    def detect_ball(self, frame: np.ndarray) -> List[Dict]:
        """
        Detect golf balls in a single frame.
        
        Args:
            frame: Input frame as numpy array
            
        Returns:
            List of detection dictionaries containing:
                - bbox: Bounding box coordinates (x, y, w, h)
                - confidence: Detection confidence score
                - center: Center point of detected ball
        """
        # Try YOLO if model is loaded
        if self.model is not None:
            try:
                results = self.model(frame, conf=self.confidence_threshold, verbose=False)
                detections = []
                
                for result in results:
                    boxes = result.boxes
                    for box in boxes:
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        conf = float(box.conf[0])
                        
                        detections.append({
                            'bbox': (int(x1), int(y1), int(x2-x1), int(y2-y1)),
                            'confidence': conf,
                            'center': (int((x1+x2)/2), int((y1+y2)/2))
                        })
                
                return detections
            except Exception as e:
                print(f"YOLO detection error: {e}, falling back to traditional CV")
        
        # Fall back to traditional CV detection
        cv_detections = self.detect_in_frame(frame)
        
        # Convert to standard format
        detections = []
        for det in cv_detections:
            x, y, r = det['x'], det['y'], det['radius']
            detections.append({
                'bbox': (x - r, y - r, 2*r, 2*r),
                'confidence': det['confidence'],
                'center': (x, y)
            })
        
        return detections
    
    def detect_in_frames(self, frames: List[np.ndarray]) -> List[List[Dict]]:
        """
        Detect golf balls across multiple frames.
        
        Args:
            frames: List of frames to process
            
        Returns:
            List of detection lists, one per frame
        """
        all_detections = []
        
        try:
            for idx, frame in enumerate(frames):
                detections = self.detect_in_frame(frame)
                all_detections.append(detections)
        except Exception as e:
            print(f"Error in detect_in_frames: {e}")
        
        return all_detections
    
    def filter_detections(self, detections: List[Dict]) -> List[Dict]:
        """
        Filter detections based on size and confidence criteria.
        
        Args:
            detections: List of raw detections
            
        Returns:
            Filtered list of valid detections
        """
        filtered = []
        
        try:
            for det in detections:
                # Check radius if available
                if 'radius' in det:
                    radius = det['radius']
                    if MIN_BALL_RADIUS_PIXELS <= radius <= MAX_BALL_RADIUS_PIXELS:
                        if det['confidence'] >= self.confidence_threshold:
                            filtered.append(det)
                # Check bbox if available
                elif 'bbox' in det:
                    x, y, w, h = det['bbox']
                    # Estimate radius from bbox
                    radius = min(w, h) / 2
                    if MIN_BALL_RADIUS_PIXELS <= radius <= MAX_BALL_RADIUS_PIXELS:
                        if det['confidence'] >= self.confidence_threshold:
                            filtered.append(det)
                else:
                    # No size info, just check confidence
                    if det['confidence'] >= self.confidence_threshold:
                        filtered.append(det)
        except Exception as e:
            print(f"Error in filter_detections: {e}")
        
        return filtered
