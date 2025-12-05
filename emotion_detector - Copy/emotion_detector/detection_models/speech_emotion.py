import librosa
import numpy as np
import tensorflow as tf

import pickle
import os

# --- Constants ---
MODEL_FILE = "speech_model.h5"
LABEL_ENCODER_FILE = "label_encoder.pkl"

# --- Global Model and Encoder (will be loaded once) ---
model = None
label_encoder = None

def load_speech_model(model_dir="."):
    """Loads the pre-trained Keras model and LabelEncoder."""
    global model, label_encoder
    
    # The models are expected to be in the same directory as this script, or we'll look 
    # for them relative to the Flask app's root later. For now, we'll assume they are 
    # in the 'detection_models' directory.
    full_model_path = os.path.join(model_dir, MODEL_FILE)
    full_encoder_path = os.path.join(model_dir, LABEL_ENCODER_FILE)
    
    if not os.path.exists(full_model_path) or not os.path.exists(full_encoder_path):
        return False, f"Missing model files: {MODEL_FILE} or {LABEL_ENCODER_FILE} not found in {model_dir}. Please provide them."

    try:
        # Load the model
        # Try loading with the older Keras API to bypass InputLayer compatibility issues
        import keras
        model = keras.models.load_model(full_model_path, compile=False)
        
        # Load the LabelEncoder
        with open(full_encoder_path, 'rb') as f:
            label_encoder = pickle.load(f)
            
        return True, "Speech model loaded successfully."
        
    except Exception as e:
        return False, f"Error loading speech model: {e}"

def extract_features(file_path):
    """Extracts MFCC features from an audio file, as seen in the notebook."""
    try:
        # Ensure the file is a valid audio file
        audio, sr = librosa.load(file_path, sr=None, mono=True) # sr=None to use native sample rate
        # The notebook used 13 MFCCs
        features = np.mean(librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=13).T, axis=0)
        return features
    except Exception as e:
        print(f"Error extracting features: {e}")
        return None

def predict_emotion_from_audio(audio_file_path):
    """
    Predicts the emotion from an audio file using the loaded model.
    """
    if model is None or label_encoder is None:
        return "ERROR", "Speech model not loaded. Cannot predict."

    features = extract_features(audio_file_path)
    if features is None:
        return "ERROR", "Failed to extract features from audio file."
        
    # Reshape features for the LSTM model: (1, 1, 13)
    # The notebook used: X_train = np.array(X_train)[:, np.newaxis, :]
    features = features[np.newaxis, np.newaxis, :]  
    
    try:
        # Predict the probabilities
        predicted_probabilities = model.predict(features, verbose=0)[0]
        
        # Sort all indices by probability (descending)
        sorted_indices = np.argsort(predicted_probabilities)[::-1]
        
        for index in sorted_indices:
            predicted_label = label_encoder.classes_[index]
            
            # Clean up label
            parts = str(predicted_label).split('_')
            emotion = parts[-1].upper()
            
            # Skip if it's an Actor ID (e.g. 'Actor_01' -> '01')
            # If the emotion string is just digits, it's likely an actor ID
            if emotion.isdigit() or str(predicted_label).lower().startswith('actor'):
                continue
                
            # Map known emotions
            if emotion == 'SURPRISE':
                return 'SURPRISE', None
            elif emotion == 'FEAR':
                return 'FEAR', None
            elif emotion == 'DISGUST':
                return 'DISGUST', None
            elif emotion == 'SAD':
                return 'SAD', None
            elif emotion == 'HAPPY':
                return 'HAPPY', None
            elif emotion == 'ANGRY':
                return 'ANGRY', None
            elif emotion == 'NEUTRAL':
                return 'NEUTRAL', None
            
            # If we got here, it might be a valid emotion we missed in the mapping above,
            # or it's a label we want to use directly if it's not a number.
            if not emotion.isdigit():
                return emotion, None
                
        return "UNKNOWN", "Could not determine a valid emotion from predictions."
        
    except Exception as e:
        return "ERROR", f"Prediction failed: {e}"

if __name__ == '__main__':
    # Test loading the model when running the module directly
    success, message = load_speech_model()
    print(message)

