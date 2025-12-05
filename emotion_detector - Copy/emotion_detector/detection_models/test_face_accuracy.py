import sys
import os
import numpy as np
import cv2

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from face_emotion import analyze_face_emotion

def test_analysis():
    print("Testing analyze_face_emotion with RetinaFace...")
    
    # Create a dummy image (black square)
    # We expect "No face" because it's just black pixels, but we want to ensure it doesn't crash
    # and that it attempts to use RetinaFace (we can't easily verify which backend it used without mocking, 
    # but we can verify it runs).
    img = np.zeros((300, 300, 3), dtype=np.uint8)
    
    try:
        emotion = analyze_face_emotion(img)
        print(f"Result for black image: '{emotion}'")
        
        if emotion == 'No face':
            print("✅ Correctly handled no face.")
        else:
            print(f"⚠️ Unexpected result: {emotion}")
            
    except Exception as e:
        print(f"❌ Failed: {e}")

if __name__ == "__main__":
    test_analysis()
