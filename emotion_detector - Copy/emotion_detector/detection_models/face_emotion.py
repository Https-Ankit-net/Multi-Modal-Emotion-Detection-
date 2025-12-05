import cv2
from deepface import DeepFace
import numpy as np

def analyze_face_emotion(image_np):
    """
    Analyzes the dominant emotion from a single image frame (numpy array).
    
    Args:
        image_np (np.array): Image frame read by OpenCV (BGR format).
        
    Returns:
        str: The dominant emotion (e.g., 'happy', 'sad', 'angry') or 'No face'.
    """
    try:
        # DeepFace expects BGR image
        # Setting enforce_detection=False allows it to proceed even if a face isn't perfectly detected, 
        # which is better for a web app stream where frames might be poor.
        result = DeepFace.analyze(image_np, actions=['emotion'], enforce_detection=False, silent=True)
        
        # DeepFace.analyze returns a list of dictionaries if multiple faces are detected,
        # or a single dictionary. We'll take the dominant emotion of the first one.
        if isinstance(result, list) and result:
            emotion = result[0].get('dominant_emotion', 'Unknown')
        elif isinstance(result, dict):
            emotion = result.get('dominant_emotion', 'Unknown')
        else:
            emotion = 'No face'
            
        return emotion
        
    except Exception as e:
        # This catches errors like model download issues or other DeepFace internal errors.
        return 'Error: ' + str(e)

if __name__ == '__main__':
    # Example usage (requires an image file or a webcam setup)
    print("Facial Emotion Detection module is ready.")

