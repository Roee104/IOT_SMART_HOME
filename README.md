# 🌱 GreenMate – Smart Greenhouse IoT System

GreenMate is a **smart greenhouse monitoring and control system** designed for **home and backyard growers**.  
The project demonstrates core **IoT concepts** learned in the course, including **MQTT publish/subscribe communication**, modular system design, automation logic, and real-time visualization.

---

## 🎯 Project Goals

- Monitor greenhouse temperature and humidity
- Allow users to define desired environmental targets
- Automatically control ventilation and irrigation
- Provide real-time monitoring, warnings, and manual override
- Demonstrate a complete MQTT-based IoT workflow

---

## 🧠 System Overview

GreenMate is built as a **distributed IoT system**, where each component runs independently and communicates via an **MQTT broker (Mosquitto)**.

**System pipeline:**

```
Sensing → Publishing → Processing → Decision Making → Actuation → Visualization → Storage
```

---

## 🧩 Main Components

- **DHT Sensor Emulator**  
  Simulates temperature and humidity readings inside the greenhouse.

- **Knob Emulator**  
  Represents a physical control used to define target temperature and humidity.

- **Data Manager**  
  Central logic unit that:
  - Subscribes to sensor data and targets
  - Applies control rules
  - Publishes commands to actuators
  - Generates warnings
  - Stores data in the database

- **Relay Emulators (Fan & Pump)**  
  Simulate actuators that react to ON/OFF commands and publish their current state.

- **GUI Application**  
  Displays live readings, targets, warnings, and device states.  
  Allows manual override of fan and pump.

- **SQLite Database**  
  Stores sensor readings, targets, warnings, and device state history.

- **MQTT Broker (Mosquitto)**  
  Handles all publish/subscribe communication between components.

---

## 🏗️ Architecture

- MQTT publish/subscribe communication model
- Loose coupling between all modules
- Event-driven processing
- Centralized decision-making with distributed devices
- Modular and scalable design

---

## 🚦 System Features

- Real-time temperature and humidity monitoring
- User-defined environmental targets
- Automatic fan and pump control
- Warning-based alert system
- Manual override via GUI
- Persistent data storage

---

## ▶️ How to Run the Project (Windows)

This project was developed and tested on **Windows** using **Python** and a **local Mosquitto MQTT broker**.

---

### 1️⃣ Prerequisites

#### Python

- Python **3.9 or newer**
- Download from: https://www.python.org/downloads/
- During installation, make sure **“Add Python to PATH”** is checked

Verify installation:

```powershell
python --version
```

#### Mosquitto MQTT Broker

- Download Mosquitto for Windows from:  
  https://mosquitto.org/download/
- Install using default settings

After installation, Mosquitto is usually located at:

```
C:\Program Files\mosquitto\
```

---

### 2️⃣ Start the MQTT Broker

Open PowerShell and run:

```powershell
& "C:\Program Files\mosquitto\mosquitto.exe"
```

Leave this terminal open — the broker must stay running.

---

### 3️⃣ Clone the Repository

```powershell
git clone <REPOSITORY_URL>
cd <REPOSITORY_FOLDER>
```

---

### 4️⃣ Install Python Dependencies

From the project root directory:

```powershell
pip install -r requirements.txt
```

If a `requirements.txt` file is not present, install dependencies manually:

```powershell
pip install paho-mqtt pyqt5
```

---

### 5️⃣ Run the System

Open **separate PowerShell terminals** for each component and run the following commands from the project root directory:

```powershell
python -m emulators.dht_emulator
python -m emulators.knob_emulator
python -m emulators.relay_emulator fan
python -m emulators.relay_emulator pump
python -m manager.data_manager
python -m gui.greenhouse_gui
```

---

## 📚 Technologies Used

- Python
- MQTT (Mosquitto)
- PyQt5
- SQLite
- Git & GitHub

---

## 📖 Academic Context

This project was developed as a **final project for an IoT course** and is fully based on:

- Course lectures
- Labs and assignments
- MQTT-based messaging and automation concepts

---

## 📎 Notes

- The database (`.db`) and presentation files (`.pptx`) are intentionally excluded from the repository.
- The system can be extended to real hardware sensors and actuators in the future.
