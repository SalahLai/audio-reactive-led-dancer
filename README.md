# Audio-Reactive LED Dancer — Real-Time DSP Lighting Sync

> Real-time music visualizer using Librosa digital signal processing to track acoustic beats and stream dynamic synchronized color frames to an ESP32 LED driver over Serial.

[![Language - Python](https://img.shields.io/badge/Language-Python%203.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![DSP - Librosa](https://img.shields.io/badge/DSP-Librosa-blue)](https://librosa.org/)
[![Hardware - ESP32](https://img.shields.io/badge/Hardware-ESP32-E7352C?logo=espressif&logoColor=white)](https://www.espressif.com/)
[![Status - Complete](https://img.shields.io/badge/Status-Complete-brightgreen)]()
[![License - MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## Overview

The **Audio-Reactive LED Dancer** bridges audio DSP and embedded hardware. It captures live system audio or loads acoustic tracks, executes real-time onset detection and tempo estimation, and broadcasts low-latency lighting frames to an ESP32 driving RGB ambient LED arrays.

---

## Features

- **Precision Onset and Beat Tracking**: Utilizes `librosa.beat.beat_track` and spectral flux algorithms to detect kick drums, transient attacks, and tempo shifts.
- **Dynamic PyQtGraph Visualizer**: Real-time waveform display and frequency spectrum visualizer rendered at 60 FPS.
- **Serial Hardware Bridge**: Automatically serializes RGB pulse instructions to the microcontroller at 115200 baud with zero noticeable lag.
- **Audio Output Flexibility**: Supports live microphone input via `sounddevice` or pre-recorded audio files.

---

## System Architecture

```mermaid
graph LR
    A[Audio Stream or File] -->|sounddevice or librosa| B[DSP Analysis Engine]
    B -->|Spectral Flux and Beat Detection| C[Beat Events and Color Modulation]
    C --> D[PyQtGraph 60 FPS Visualizer]
    C -->|Serial UART 115200 baud| E[ESP32 LED Controller]
    E -->|Hardware PWM| F[RGB LED Array]
```

---

## Project Structure

```text
audio-reactive-led-dancer/
├── python_visualizer/               # Python DSP & GUI Pipeline
│   ├── main.py                      # Audio capture, beat detection, and GUI
│   └── requirements.txt             # sounddevice, librosa, pyqtgraph, pyserial
├── firmware/                        # ESP32 Serial PWM Receiver
│   ├── src/main.cpp                 # Serial packet parser & PWM driver
│   └── platformio.ini
└── README.md
```

---

## Getting Started

### 1. Install Python Dependencies

```bash
cd python_visualizer
pip install -r requirements.txt
```

### 2. Flash ESP32 Firmware

```bash
cd ../firmware
pio run --target upload
```

### 3. Launch the Visualizer

```bash
python ../python_visualizer/main.py
```

---

## Author

**Salah Lai**
- GitHub: [@SalahLai](https://github.com/SalahLai)
- Email: salah.lai.icloud@gmail.com

---

## License

This project is open-source and licensed under the [MIT License](LICENSE).
