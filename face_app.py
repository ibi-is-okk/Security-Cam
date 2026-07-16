import cv2
import face_recognition
import ctypes
import os
import time

# Configuration
BASE_DIR = "my_faces"
LOCK_THRESHOLD = 5  # Allow a few frames of buffer before locking

def setup_directory():
    """Ensure the base directory exists."""
    if not os.path.exists(BASE_DIR):
        os.makedirs(BASE_DIR)

def register_new_user():
    """Captures multiple photos of a new user from the camera and saves them in a new folder."""
    setup_directory()
    username = input("Enter the name of the new user to register: ").strip().lower()
    if not username:
        print("Invalid username. Registration cancelled.")
        return
        
    user_folder = os.path.join(BASE_DIR, username)
    if os.path.exists(user_folder):
        print(f"User '{username}' already exists. We will add more photos to their folder.")
    else:
        os.makedirs(user_folder)
        
    print(f"\n--- Registering {username.upper()} ---")
    print("Look at the camera. We will automatically take 5 photos.")
    print("Try to tilt your head slightly or change expressions between flashes!")
    time.sleep(2)

    cap = cv2.VideoCapture(0)
    photos_taken = 0
    
    while photos_taken < 5:
        ret, frame = cap.read()
        if not ret:
            print("Webcam error. Retrying...")
            continue

        # Countdown display overlay
        display_frame = frame.copy()  #draw the green countdown text only on the window screen, leaving the original raw image clean when we save it to disk.
        cv2.putText(display_frame, f"Capturing photo {photos_taken + 1}/5 in 2 seconds...", 
                    (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow("Registering...", display_frame)
        cv2.waitKey(1)
        
        # Flash wait cycle
        time.sleep(2)
        
        # Take the actual picture
        ret, frame = cap.read()
        if ret:
            photo_path = os.path.join(user_folder, f"face_{photos_taken + 1}.jpg")
            cv2.imwrite(photo_path, frame)
            print(f"Captured {photo_path}")
            
            # Show a brief visual "flash" effect
            flash = frame.copy()
            flash[:] = 255
            cv2.imshow("Registering...", flash)
            cv2.waitKey(100)
            
            photos_taken += 1

    cap.release()
    cv2.destroyAllWindows()
    print(f"Registration complete for {username.upper()}!\n")

def load_all_users():
    """
    Scans 'my_faces' subdirectories.
    Returns:
        known_encodings: List of face encodings
        known_names: List of strings mapping each encoding to a username
    """
    known_encodings = []
    known_names = []
    valid_extensions = ('.jpg', '.jpeg', '.png', '.webp')

    if not os.path.exists(BASE_DIR) or not os.listdir(BASE_DIR):
        print(f"No registered users found in '{BASE_DIR}'.")
        return [], []

    print("Loading security database...")
    for item in os.listdir(BASE_DIR):
        item_path = os.path.join(BASE_DIR, item)
        
        # Process if it is a folder (representing a unique user)
        if os.path.isdir(item_path):
            user_name = item.upper()
            print(f"Scanning profile: [{user_name}]")
            
            for filename in os.listdir(item_path):
                if filename.lower().endswith(valid_extensions):
                    file_path = os.path.join(item_path, filename)
                    try:
                        #It loads the file: face_recognition.load_image_file().
                        #It generates facial coordinates: face_recognition.face_encodings().
                        #If a face is found in the photo, the 128-dimensional vector is saved to the known_encodings list
                        image = face_recognition.load_image_file(file_path)
                        encodings = face_recognition.face_encodings(image)
                        
                        if len(encodings) > 0:
                            known_encodings.append(encodings[0])
                            known_names.append(user_name)
                        else:
                            print(f"  ⚠️ Skipping {filename}: No face detected.")
                    except Exception as e:
                        print(f"  ❌ Could not load {filename}: {e}")

    return known_encodings, known_names

def run_security_monitor():
    # 1. Load profiles
    known_encodings, known_names = load_all_users()
    
    if not known_encodings:
        print("ERROR: No authorized profiles loaded. Cannot start security monitor.")
        return

    print(f"\nInitialized. Registered Users in memory: {list(set(known_names))}")
    print("Security Monitor ACTIVE. Keep this window running in the background.")
    
    video_capture = cv2.VideoCapture(0)
    unauthorized_frame_count = 0

    while True:
        ret, frame = video_capture.read()
        if not ret:
            break

        # Fast scaling
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25) # lower resolution
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_small_frame) #finds the pixel coordinates of the bounding boxes containing faces.
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

        # We assume danger unless a validated authorized user is in frame
        intruder_detected = False
        current_user_name = "UNKNOWN"

        if len(face_encodings) > 0:
            for face_encoding in face_encodings:
                # Compare face against all stored profiles
                matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.5)
                
                if True in matches:
                    # Find the name of the first match
                    first_match_index = matches.index(True)
                    current_user_name = known_names[first_match_index]
                else:
                    # An unrecognized face is present in the feed
                    intruder_detected = True
        else:
            # OPTIONAL: Uncomment the line below to lock the machine when nobody is there
            # intruder_detected = True
            pass

        # 3. Handle Lock Action
        if intruder_detected:
            unauthorized_frame_count += 1
            print(f"⚠️ [WARNING] Unauthorized face! Lock countdown: {unauthorized_frame_count}/{LOCK_THRESHOLD}")
            
            if unauthorized_frame_count >= LOCK_THRESHOLD:
                print("🔒 SECURITY VIOLATION: LOCKING WORKSTATION!")
                video_capture.release()
                cv2.destroyAllWindows()
                ctypes.windll.user32.LockWorkStation() #low-level call to the Windows kernel to lock your computer instantly
                break
        else:
            unauthorized_frame_count = 0

        # Draw Interface overlays
        for (top, right, bottom, left) in face_locations:
            top, right, bottom, left = top * 4, right * 4, bottom * 4, left * 4
            color = (0, 0, 255) if current_user_name == "UNKNOWN" else (0, 255, 0)
            
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            cv2.putText(frame, current_user_name, (left, top - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        cv2.imshow('Security Monitor Active', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    video_capture.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    setup_directory()
    
    # Simple terminal menu on startup
    print("====================================")
    print("     WEBCAM LOCK SECURITY SYSTEM     ")
    print("====================================")
    print("1. Start Security Monitor (uses existing 'my_faces' profiles)")
    print("2. Register a new user profile via camera")
    choice = input("Select an option (1 or 2): ").strip()
    
    if choice == '2':
        register_new_user()
        # Automatically run monitor after registration
        run_security_monitor()
    else:
        run_security_monitor()