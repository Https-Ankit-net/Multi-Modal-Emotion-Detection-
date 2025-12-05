import wave
import struct
import math

def create_wav(filename):
    sample_rate = 44100
    duration = 1.0 # seconds
    frequency = 440.0 # Hz

    print(f"Generating {filename}...")
    
    with wave.open(filename, 'w') as obj:
        obj.setnchannels(1) # mono
        obj.setsampwidth(2) # 2 bytes per sample
        obj.setframerate(sample_rate)
        
        n_frames = int(duration * sample_rate)
        data = []
        
        for i in range(n_frames):
            value = int(32767.0 * math.sin(2.0 * math.pi * frequency * i / sample_rate))
            data.append(struct.pack('<h', value))
            
        obj.writeframes(b''.join(data))
        
    print(f"Saved {filename}")

if __name__ == "__main__":
    create_wav("test_audio.wav")
