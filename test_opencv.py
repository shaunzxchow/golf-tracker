import cv2
import numpy as np
import os

print("Testing OpenCV installation...")
print(f"OpenCV version: {cv2.__version__}")

# Create a test image
img = np.zeros((480, 640, 3), dtype=np.uint8)

# Draw a white circle
cv2.circle(img, (320, 240), 50, (255, 255, 255), -1)

# Ensure results directory exists
os.makedirs('data/results', exist_ok=True)

# Save the image
output_path = 'data/results/test_circle.jpg'
cv2.imwrite(output_path, img)

print(f"✓ Test image saved to {output_path}")
print("✓ OpenCV is working correctly!")