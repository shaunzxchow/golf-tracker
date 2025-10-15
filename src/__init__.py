"""
Golf Ball Tracker - Source Package

This package contains the core modules for golf ball detection, tracking,
and trajectory analysis.
"""

__version__ = '0.1.0'
__author__ = 'Golf Ball Tracker Team'

from .video_processor import VideoProcessor
from .ball_detector import BallDetector
from .ball_tracker import BallTracker
from .trajectory_analyzer import TrajectoryAnalyzer
from .landing_predictor import LandingPredictor

__all__ = [
    'VideoProcessor',
    'BallDetector',
    'BallTracker',
    'TrajectoryAnalyzer',
    'LandingPredictor',
]
