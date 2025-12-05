import sys
import os
import numpy as np
from unittest.mock import MagicMock

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import speech_emotion

def test_fallback():
    # Mock the model and label encoder
    speech_emotion.model = MagicMock()
    speech_emotion.label_encoder = MagicMock()
    
    # Setup classes: 0=Actor_01, 1=HAPPY, 2=SAD
    speech_emotion.label_encoder.classes_ = np.array(['Actor_01', 'HAPPY', 'SAD'])
    
    # Mock prediction: High prob for Actor_01, then HAPPY, then SAD
    # Probabilities: [0.6, 0.3, 0.1]
    # argsort returns indices: [2, 1, 0] (ascending) -> [0, 1, 2] (descending top 3)
    # Wait, argsort sorts ascending.
    # [0.1, 0.3, 0.6] -> indices [2, 1, 0]
    # We want [0.6, 0.3, 0.1] -> indices [0, 1, 2]
    
    # Let's just mock the return of predict
    # The code does: predicted_probabilities = model.predict(features, verbose=0)[0]
    # So predict should return [[0.6, 0.3, 0.1]]
    speech_emotion.model.predict.return_value = np.array([[0.6, 0.3, 0.1]])
    
    # Mock extract_features to return something valid
    speech_emotion.extract_features = MagicMock(return_value=np.zeros((13,)))
    
    print("Testing fallback logic...")
    emotion, error = speech_emotion.predict_emotion_from_audio("dummy.wav")
    
    print(f"Predicted Emotion: {emotion}")
    
    if emotion == 'HAPPY':
        print("SUCCESS: Fallback worked (skipped Actor_01)")
    else:
        print(f"FAILURE: Expected HAPPY, got {emotion}")

if __name__ == "__main__":
    test_fallback()
