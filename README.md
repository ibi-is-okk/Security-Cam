# CamLock: Face Recognition Screen Lock

An automated physical security system that uses your webcam to monitor who is in front of your PC. If an unauthorized person is detected for more than 5 consecutive frames, the system automatically locks your Windows workstation.

## Features
- **Multi-User Profiles:** Register multiple authorized users by organizing them into subfolders under `my_faces/`.
- **Fast Detection:** Downsizes webcam input to 25% scale for rapid, low-latency CPU processing.
- **Auto-Lock:** Leverages low-level Windows APIs (`ctypes`) to lock your workstation instantly upon security breach.
- **Easy Registration:** Built-in face registration wizard captures 5 distinct angles with on-screen visual feedback.

## Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/YOUR_USERNAME/CamLock-Security.git](https://github.com/YOUR_USERNAME/CamLock-Security.git)
   cd CamLock-Security
