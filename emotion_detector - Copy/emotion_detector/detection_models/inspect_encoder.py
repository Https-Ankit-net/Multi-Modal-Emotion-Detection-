import pickle
import os
import sys

def inspect():
    encoder_path = "label_encoder.pkl"
    try:
        with open(encoder_path, 'rb') as f:
            label_encoder = pickle.load(f)
        
        if hasattr(label_encoder, 'classes_'):
            print("Classes count:", len(label_encoder.classes_))
            for i, c in enumerate(label_encoder.classes_):
                print(f"Class {i}: '{c}'")
        else:
            print("No classes_ attribute.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect()
