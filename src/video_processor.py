"""
Video Processor Module

This module handles video input, frame extraction, and preprocessing for golf ball tracking.
It supports various video formats and provides tools for extracting frames at specified
frame rates and time windows.
"""

import cv2
import numpy as np
from pathlib import Path
from typing import List, Tuple, Optional, Dict
import sys
import os
sys.path.append(str(Path(__file__).parent.parent))
from config.settings import VIDEO_FPS, IMPACT_WINDOW_SECONDS


class VideoProcessor:
    """
    Processes video files for golf ball tracking.
    
    This class handles video loading, frame extraction, and preprocessing operations
    required for ball detection and tracking.
    
    Attributes:
        video_path (Path): Path to the video file
        fps (int): Frames per second for processing
        impact_window (float): Time window in seconds around impact
    """
    
    def __init__(self, video_path: str, fps: int = VIDEO_FPS):
        """
        Initialize the VideoProcessor.
        
        Args:
            video_path: Path to the video file
            fps: Target frames per second for processing
        """
        self.video_path = Path(video_path)
        self.fps = fps
        self.impact_window = IMPACT_WINDOW_SECONDS
        
        # Open video and get properties
        self.cap = cv2.VideoCapture(str(self.video_path))
        if not self.cap.isOpened():
            raise ValueError(f"Unable to open video file: {self.video_path}")
        
        # Get video properties
        self.video_fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.duration = self.frame_count / self.video_fps if self.video_fps > 0 else 0
    
    def get_info(self) -> Dict[str, float]:
        """
        Get video information.
        
        Returns:
            Dictionary containing fps, width, height, frame_count, duration
        """
        return {
            'fps': self.video_fps,
            'width': self.width,
            'height': self.height,
            'frame_count': self.frame_count,
            'duration': self.duration
        }
    
    def _quick_ball_check(self, frame: np.ndarray) -> bool:
        """
        Quick check if a frame contains a golf ball.
        
        Args:
            frame: Input frame
            
        Returns:
            True if ball likely present, False otherwise
        """
        try:
            # Convert to HSV
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            
            # Create mask for white (golf balls are typically white)
            white_mask = cv2.inRange(hsv, (0, 0, 200), (180, 30, 255))
            
            # Create mask for yellow (some golf balls are yellow)
            yellow_mask = cv2.inRange(hsv, (20, 100, 100), (30, 255, 255))
            
            # Combine masks
            combined_mask = cv2.bitwise_or(white_mask, yellow_mask)
            
            # Find contours
            contours, _ = cv2.findContours(combined_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Check each contour
            for contour in contours:
                area = cv2.contourArea(contour)
                if 20 <= area <= 500:
                    # Calculate circularity
                    perimeter = cv2.arcLength(contour, True)
                    if perimeter > 0:
                        circularity = 4 * np.pi * area / (perimeter * perimeter)
                        if circularity > 0.6:
                            return True
            
            return False
        except Exception as e:
            print(f"Error in _quick_ball_check: {e}")
            return False
    
    def _detect_by_motion(self) -> Tuple[int, float]:
        """
        Detect impact frame by finding maximum motion.
        
        Returns:
            Tuple of (frame_number, confidence_score)
        """
        try:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            
            max_motion = 0
            impact_frame = 0
            prev_frame = None
            frame_idx = 0
            
            while True:
                ret, frame = self.cap.read()
                if not ret:
                    break
                
                # Convert to grayscale
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                if prev_frame is not None:
                    # Calculate frame difference
                    diff = cv2.absdiff(prev_frame, gray)
                    motion = np.sum(diff)
                    
                    if motion > max_motion:
                        max_motion = motion
                        impact_frame = frame_idx
                
                prev_frame = gray
                frame_idx += 1
            
            # Calculate confidence based on motion intensity
            confidence = min(1.0, max_motion / (self.width * self.height * 50))
            
            return impact_frame, confidence
        except Exception as e:
            print(f"Error in _detect_by_motion: {e}")
            return 0, 0.0
    
    def _detect_ball_appearance(self) -> Tuple[int, float]:
        """
        Detect impact by finding when ball first appears.
        
        Returns:
            Tuple of (frame_number, confidence_score)
        """
        try:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            
            frame_idx = 0
            ball_found = False
            first_ball_frame = 0
            
            while True:
                ret, frame = self.cap.read()
                if not ret:
                    break
                
                if self._quick_ball_check(frame):
                    if not ball_found:
                        first_ball_frame = frame_idx
                        ball_found = True
                        break
                
                frame_idx += 1
            
            confidence = 0.8 if ball_found else 0.0
            
            return first_ball_frame, confidence
        except Exception as e:
            print(f"Error in _detect_ball_appearance: {e}")
            return 0, 0.0
    
    def find_impact_multimethod(self) -> Dict[str, any]:
        """
        Find impact frame using multiple detection methods.
        
        Returns:
            Dictionary containing frame number, confidence, and method used
        """
        try:
            # Method 1: Motion detection
            motion_frame, motion_confidence = self._detect_by_motion()
            
            # Method 2: Ball appearance
            ball_frame, ball_confidence = self._detect_ball_appearance()
            
            # Compare results
            if abs(motion_frame - ball_frame) <= 10:
                # Methods agree within 10 frames
                avg_frame = int((motion_frame + ball_frame) / 2)
                avg_confidence = (motion_confidence + ball_confidence) / 2
                return {
                    'frame': avg_frame,
                    'confidence': avg_confidence,
                    'method': 'consensus'
                }
            else:
                # Use method with highest confidence
                if motion_confidence >= ball_confidence:
                    return {
                        'frame': motion_frame,
                        'confidence': motion_confidence,
                        'method': 'motion'
                    }
                else:
                    return {
                        'frame': ball_frame,
                        'confidence': ball_confidence,
                        'method': 'ball_appearance'
                    }
        except Exception as e:
            print(f"Error in find_impact_multimethod: {e}")
            return {'frame': 0, 'confidence': 0.0, 'method': 'error'}
    
    def extract_impact_window(self, impact_frame: int, window_seconds: float = None) -> List[np.ndarray]:
        """
        Extract frames around the impact frame.
        
        Args:
            impact_frame: Frame number of impact
            window_seconds: Time window in seconds (uses default if None)
            
        Returns:
            List of frames around impact
        """
        if window_seconds is None:
            window_seconds = self.impact_window
        
        try:
            # Calculate frame range
            window_frames = int(window_seconds * self.video_fps)
            start_frame = max(0, impact_frame - window_frames)
            end_frame = min(self.frame_count - 1, impact_frame + window_frames)
            
            frames = []
            
            # Extract frames
            for frame_idx in range(start_frame, end_frame + 1):
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = self.cap.read()
                if ret:
                    frames.append(frame)
            
            return frames
        except Exception as e:
            print(f"Error in extract_impact_window: {e}")
            return []
    
    def save_frame(self, frame: np.ndarray, output_path: str) -> bool:
        """
        Save a frame to disk.
        
        Args:
            frame: Frame to save
            output_path: Path to save frame
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Save frame
            success = cv2.imwrite(output_path, frame)
            return success
        except Exception as e:
            print(f"Error saving frame: {e}")
            return False
    
    def load_video(self) -> bool:
        """
        Load the video file.
        
        Returns:
            True if video loaded successfully, False otherwise
        """
        self.cap = cv2.VideoCapture(str(self.video_path))
        return self.cap.isOpened()
    
    def extract_frames(self, start_time: float = 0, end_time: Optional[float] = None) -> List[np.ndarray]:
        """
        Extract frames from the video.
        
        Args:
            start_time: Start time in seconds
            end_time: End time in seconds (None for entire video)
            
        Returns:
            List of frames as numpy arrays
        """
        try:
            frames = []
            
            # Calculate frame range
            start_frame = int(start_time * self.video_fps)
            end_frame = int(end_time * self.video_fps) if end_time else self.frame_count
            
            # Extract frames
            for frame_idx in range(start_frame, end_frame):
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = self.cap.read()
                if ret:
                    frames.append(frame)
                else:
                    break
            
            return frames
        except Exception as e:
            print(f"Error extracting frames: {e}")
            return []
    
    def preprocess_frame(self, frame: np.ndarray) -> np.ndarray:
        """
        Preprocess a single frame for ball detection.
        
        Args:
            frame: Input frame
            
        Returns:
            Preprocessed frame
        """
        try:
            # Apply denoising
            preprocessed = cv2.fastNlMeansDenoisingColored(frame, None, 10, 10, 7, 21)
            return preprocessed
        except Exception as e:
            print(f"Error preprocessing frame: {e}")
            return frame
    
    def release(self):
        """Release video capture resources."""
        if self.cap is not None:
            self.cap.release()
    
    def __del__(self):
        """Destructor to ensure resources are released."""
        self.release()
