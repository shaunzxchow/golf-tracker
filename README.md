# Golf Ball Trajectory Tracker

AI-powered golf ball detection and landing prediction system using computer vision and machine learning

## Overview

This project uses computer vision and machine learning techniques to track golf balls in video footage, analyze their trajectory, and predict landing positions. The system leverages YOLO for object detection and advanced algorithms for trajectory analysis.

## Setup Instructions (Windows)

### Prerequisites
- Python 3.8 or higher
- Git

### Installation

1. Clone or download this repository:
```bash
cd golf-ball-tracker
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
```bash
venv\Scripts\activate
```

4. Install required packages:
```bash
pip install -r requirements.txt
```

## Basic Usage

### Processing a Golf Swing Video

```python
from src.video_processor import VideoProcessor
from src.ball_detector import BallDetector
from src.ball_tracker import BallTracker
from src.trajectory_analyzer import TrajectoryAnalyzer

# Initialize components
processor = VideoProcessor('data/videos/swing.mp4')
detector = BallDetector()
tracker = BallTracker()
analyzer = TrajectoryAnalyzer()

# Process video
frames = processor.extract_frames()
detections = detector.detect_ball(frames)
trajectory = tracker.track_ball(detections)
analysis = analyzer.analyze_trajectory(trajectory)

print(f"Predicted landing position: {analysis['landing_position']}")
```

## Project Structure

```
golf-ball-tracker/
├── data/               # Data storage
│   ├── videos/        # Golf swing videos
│   ├── trackman/      # TrackMan CSV data
│   ├── results/       # Processed outputs
│   └── training/      # YOLO training data
├── src/               # Source code
├── notebooks/         # Jupyter notebooks
├── tests/             # Unit tests
├── models/            # Trained models
└── config/            # Configuration files
```

## Features

- High-speed video processing (240 FPS support)
- YOLO-based ball detection
- Multi-frame trajectory tracking
- Landing position prediction
- TrackMan data integration
- Comprehensive analysis and visualization

## License

This project is provided as-is for educational and research purposes.
