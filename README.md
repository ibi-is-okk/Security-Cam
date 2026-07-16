# 🛡️ CamLock Security System

[![Platform](https://img.shields.io/badge/platform-Windows-blue.svg)](https://microsoft.com)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An automated physical security desktop application that uses your webcam to monitor your PC. If an unrecognized person sits in front of your computer for more than 5 consecutive frames, the application leverages native Windows APIs to lock your workstation instantly.

---

## 🚀 Quick Download & Install (For Regular Users)

If you just want to use the application without dealing with Python or VS Code, you can download our pre-compiled installer:

1. Go to the [**Releases**](https://github.com/YOUR_USERNAME/CamLock-Security/releases) tab on the right side of this page.
2. Download **`CamLock_Setup.exe`**.
3. Run the installer and follow the Setup Wizard (creates a desktop shortcut automatically).
4. Launch the application, register your face, and click **Start Shield**!

---

## 💻 Developer Guide (Running from Source)

If you want to clone this repository, tweak the code, or run it locally, follow these steps:

### Prerequisites
* **Windows OS** (required for the low-level screen locking API).
* **Python 3.8 or higher** installed.
* A working webcam.

### Installation & Setup

1. **Clone this repository:**
   ```bash
   git clone [https://github.com/YOUR_USERNAME/CamLock-Security.git](https://github.com/YOUR_USERNAME/CamLock-Security.git)
   cd CamLock-Security
