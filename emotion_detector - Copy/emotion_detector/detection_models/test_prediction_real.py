import sys
import os

# Add parent directory to path to allow imports if needed, but we are in the same dir as the module
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from speech_emotion import load_speech_model, predict_emotion_from_audio

def test():
    print("Loading model...")
    success, msg = load_speech_model(".")
    print(f"Load success: {success}, Message: {msg}")
    
    if not success:
        return

    audio_file = "test_audio.wav"
    if not os.path.exists(audio_file):
        print("Audio file not found. Run create_test_audio.py first.")
        return

    print(f"Predicting on {audio_file}...")
    emotion, error = predict_emotion_from_audio(audio_file)
    
    print(f"Result Emotion: '{emotion}'")
    print(f"Result Error: '{error}'")
    print(f"Type of Emotion: {type(emotion)}")

if __name__ == "__main__":
    test()
