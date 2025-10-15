"""
Unit Tests for Ball Detection Module

This module contains unit tests for the ball detection functionality,
including YOLO model loading, detection accuracy, and filtering.
"""

import unittest
import numpy as np
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from src.ball_detector import BallDetector
from src.video_processor import VideoProcessor
from src.ball_tracker import BallTracker
from src.trajectory_analyzer import TrajectoryAnalyzer
from src.landing_predictor import LandingPredictor


class TestBallDetector(unittest.TestCase):
    """Test cases for BallDetector class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.detector = BallDetector()
        
    def test_detector_initialization(self):
        """Test that detector initializes correctly."""
        self.assertIsNotNone(self.detector)
        self.assertIsNotNone(self.detector.confidence_threshold)
        
    def test_detect_ball_returns_list(self):
        """Test that detect_ball returns a list."""
        # Create dummy frame
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        result = self.detector.detect_ball(frame)
        self.assertIsInstance(result, list)
        
    def test_filter_detections(self):
        """Test detection filtering logic."""
        detections = []
        filtered = self.detector.filter_detections(detections)
        self.assertIsInstance(filtered, list)


class TestVideoProcessor(unittest.TestCase):
    """Test cases for VideoProcessor class."""
    
    def test_processor_initialization(self):
        """Test that processor initializes correctly."""
        processor = VideoProcessor('dummy_path.mp4')
        self.assertIsNotNone(processor)
        self.assertEqual(processor.video_path.name, 'dummy_path.mp4')


class TestBallTracker(unittest.TestCase):
    """Test cases for BallTracker class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.tracker = BallTracker()
        
    def test_tracker_initialization(self):
        """Test that tracker initializes correctly."""
        self.assertIsNotNone(self.tracker)
        self.assertEqual(len(self.tracker.trajectory), 0)
        
    def test_reset_tracking(self):
        """Test reset functionality."""
        self.tracker.trajectory = [{'x': 0, 'y': 0}]
        self.tracker.reset()
        self.assertEqual(len(self.tracker.trajectory), 0)


class TestTrajectoryAnalyzer(unittest.TestCase):
    """Test cases for TrajectoryAnalyzer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.analyzer = TrajectoryAnalyzer()
        
    def test_analyzer_initialization(self):
        """Test that analyzer initializes correctly."""
        self.assertIsNotNone(self.analyzer)
        self.assertGreater(self.analyzer.gravity, 0)
        
    def test_analyze_trajectory_returns_dict(self):
        """Test that analysis returns proper dictionary."""
        trajectory = []
        result = self.analyzer.analyze_trajectory(trajectory)
        self.assertIsInstance(result, dict)
        self.assertIn('launch_angle', result)
        self.assertIn('landing_position', result)


class TestLandingPredictor(unittest.TestCase):
    """Test cases for LandingPredictor class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.predictor = LandingPredictor()
        
    def test_predictor_initialization(self):
        """Test that predictor initializes correctly."""
        self.assertIsNotNone(self.predictor)
        self.assertGreater(self.predictor.gravity, 0)
        
    def test_predict_landing_returns_tuple(self):
        """Test that prediction returns coordinate tuple."""
        trajectory = []
        result = self.predictor.predict_landing(trajectory, fps=240)
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)


if __name__ == '__main__':
    unittest.main()
