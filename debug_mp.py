import sys
print(f"Python Executable: {sys.executable}")
print(f"Python Version: {sys.version}")

try:
    import mediapipe as mp
    print(f"MediaPipe File: {mp.__file__}")
    print(f"MediaPipe Dir: {dir(mp)}")
    
    if hasattr(mp, 'solutions'):
        print("mp.solutions EXISTS")
    else:
        print("mp.solutions MISSING")
except Exception as e:
    print(f"Error: {e}")
