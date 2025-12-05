from deepface import DeepFace
import cv2
import numpy as np

def test_backends():
    # Create a dummy image (black square) just to see if the backend loads
    # Ideally we'd use a real face, but we just want to check import availability first.
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    
    backends = ['opencv', 'ssd', 'dlib', 'mtcnn', 'retinaface', 'mediapipe']
    
    print("Testing backends...")
    for backend in backends:
        try:
            print(f"Testing {backend}...")
            # We expect this to fail finding a face, but if it raises an ImportError or similar, we know it's missing.
            DeepFace.extract_faces(img_path=img, detector_backend=backend, enforce_detection=False)
            print(f"✅ {backend} is available.")
        except ValueError as e:
            # "Face could not be detected" is fine, it means the backend loaded.
            if "Face could not be detected" in str(e) or "Face could not be detected" in str(e): 
                 print(f"✅ {backend} is available (but found no face, which is expected).")
            else:
                 print(f"✅ {backend} is available (Error: {e})")
        except Exception as e:
            print(f"❌ {backend} failed: {e}")

if __name__ == "__main__":
    test_backends()
