"""
Main entry point for Golf Ball Tracker

This script processes a golf video to detect the impact frame and track the ball.
"""

import sys
import os
import cv2
import numpy as np
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

from video_processor import VideoProcessor
from ball_detector import BallDetector
from config.settings import RESULTS_DIR


def main():
    """Main function to process golf ball video."""
    
    # Check command line arguments
    if len(sys.argv) < 2:
        print("Usage: python main.py <path_to_video>")
        print("Example: python main.py data/videos/shot001.mp4")
        sys.exit(1)
    
    video_path = sys.argv[1]
    
    # Verify video file exists
    if not os.path.exists(video_path):
        print(f"Error: Video file not found: {video_path}")
        sys.exit(1)
    
    print("=" * 60)
    print("GOLF BALL TRACKER")
    print("=" * 60)
    print(f"\nProcessing video: {video_path}\n")
    
    try:
        # Step 1: Create VideoProcessor instance
        print("Step 1: Initializing video processor...")
        processor = VideoProcessor(video_path)
        
        # Step 2: Print video info
        print("\nStep 2: Video Information:")
        video_info = processor.get_info()
        print(f"  - FPS: {video_info['fps']:.2f}")
        print(f"  - Resolution: {video_info['width']}x{video_info['height']}")
        print(f"  - Frame Count: {video_info['frame_count']}")
        print(f"  - Duration: {video_info['duration']:.2f} seconds")
        
        # Step 3: Detect impact frame
        print("\nStep 3: Detecting impact frame...")
        impact_result = processor.find_impact_multimethod()
        impact_frame = impact_result['frame']
        confidence = impact_result['confidence']
        method = impact_result['method']
        
        print(f"  - Impact Frame: {impact_frame}")
        print(f"  - Confidence: {confidence:.2f}")
        print(f"  - Detection Method: {method}")
        
        # Step 4: Extract impact window
        print("\nStep 4: Extracting impact window (1 second)...")
        frames = processor.extract_impact_window(impact_frame, window_seconds=1.0)
        print(f"  - Extracted {len(frames)} frames")
        
        if len(frames) == 0:
            print("\nError: No frames extracted. Cannot proceed.")
            processor.release()
            sys.exit(1)
        
        # Step 5: Create BallDetector instance
        print("\nStep 5: Initializing ball detector...")
        detector = BallDetector()
        
        # Try to load YOLO model (will fall back to CV if not available)
        detector.load_model()
        
        # Step 6: Detect ball in all extracted frames
        print("\nStep 6: Detecting ball in extracted frames...")
        all_detections = detector.detect_in_frames(frames)
        
        # Count frames with detections
        frames_with_ball = sum(1 for dets in all_detections if len(dets) > 0)
        
        # Step 7: Print summary
        print("\nStep 7: Detection Summary:")
        print(f"  - Detected ball in {frames_with_ball} out of {len(frames)} frames")
        print(f"  - Detection rate: {(frames_with_ball/len(frames)*100):.1f}%")
        
        # Step 8: Save first 5 frames with detected ball
        print("\nStep 8: Saving annotated frames...")
        
        # Create results directory if it doesn't exist
        os.makedirs(RESULTS_DIR, exist_ok=True)
        
        saved_count = 0
        for frame_idx, (frame, detections) in enumerate(zip(frames, all_detections)):
            if len(detections) > 0 and saved_count < 5:
                # Draw detections on frame
                annotated_frame = frame.copy()
                
                for det in detections:
                    x, y, radius = det['x'], det['y'], det['radius']
                    confidence = det['confidence']
                    
                    # Draw circle
                    cv2.circle(annotated_frame, (x, y), radius, (0, 255, 0), 2)
                    
                    # Draw center point
                    cv2.circle(annotated_frame, (x, y), 3, (0, 0, 255), -1)
                    
                    # Add confidence text
                    text = f"{confidence:.2f}"
                    cv2.putText(
                        annotated_frame,
                        text,
                        (x + radius + 5, y),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5,
                        (0, 255, 0),
                        1
                    )
                
                # Save frame
                output_path = RESULTS_DIR / f"detection_{saved_count+1:02d}_frame_{frame_idx:04d}.jpg"
                processor.save_frame(annotated_frame, str(output_path))
                print(f"  - Saved: {output_path}")
                
                saved_count += 1
        
        if saved_count == 0:
            print("  - No frames with ball detections to save")
        else:
            print(f"\nSaved {saved_count} annotated frames to {RESULTS_DIR}")
        
        # Clean up
        processor.release()
        
        print("\n" + "=" * 60)
        print("PROCESSING COMPLETE")
        print("=" * 60)
        
    except Exception as e:
        print(f"\nError during processing: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
