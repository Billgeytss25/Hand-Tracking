try:
    import mediapipe as mp
    import mediapipe.python.solutions
    print("Explicit import of solutions SUCCESS")
    print(f"mp.solutions is now: {mp.solutions}")
except ImportError as e:
    print(f"Explicit import FAILED: {e}")
except AttributeError as e:
    print(f"Attribute Error: {e}")
