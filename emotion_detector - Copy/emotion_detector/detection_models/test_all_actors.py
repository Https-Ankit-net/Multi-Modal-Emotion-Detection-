import sys
import os
import numpy as np
from unittest.mock import MagicMock

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import speech_emotion

def test_all_actors():
    # Mock the model and label encoder
    speech_emotion.model = MagicMock()
    speech_emotion.label_encoder = MagicMock()
    
    # Setup classes: 4 classes. 3 Actors, 1 Emotion.
    speech_emotion.label_encoder.classes_ = np.array(['Actor_01', 'Actor_02', 'Actor_03', 'HAPPY'])
    
    # Mock prediction: Top 3 are Actors. HAPPY is last.
    # Probabilities: [0.4, 0.3, 0.2, 0.1]
    # argsort (ascending): [3, 2, 1, 0] -> indices for [0.1, 0.2, 0.3, 0.4]
    # We want indices [0, 1, 2, 3] to be sorted as [0, 1, 2, 3] descending?
    # No, we want probabilities such that indices 0, 1, 2 are top.
    
    # Let's say probs are [0.4, 0.3, 0.2, 0.1]
    # argsort: [3, 2, 1, 0] -> indices of values [0.1, 0.2, 0.3, 0.4]
    # Wait, argsort sorts from low to high.
    # So indices will be [3, 2, 1, 0].
    # Top 3 (last 3 reversed): [0, 1, 2].
    # These correspond to Actor_01, Actor_02, Actor_03.
    
    speech_emotion.model.predict.return_value = np.array([[0.4, 0.3, 0.2, 0.1]])
    
    # Mock extract_features
    speech_emotion.extract_features = MagicMock(return_value=np.zeros((13,)))
    
    print("Testing all-actors scenario...")
    emotion, error = speech_emotion.predict_emotion_from_audio("dummy.wav")
    
    print(f"Predicted Emotion: {emotion}")
    print(f"Error: {error}")
    
    if error:
        print("✅ Reproduced: Got error because top 3 were actors.")
    else:
        print(f"❌ Failed to reproduce: Got {emotion}")

if __name__ == "__main__":
    test_all_actors()
