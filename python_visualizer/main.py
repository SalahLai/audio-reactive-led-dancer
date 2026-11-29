import sounddevice as sd
import numpy as np
import librosa
import pyqtgraph as pg
from pyqtgraph.Qt import QtWidgets
import sys
import threading
import time
import json
import serial
import os

# ==== CONFIG ====
SAMPLE_RATE = 22050
BLOCK_DURATION = 2.0
BLOCK_SIZE = int(SAMPLE_RATE * BLOCK_DURATION)
SERIAL_PORT = 'COM5'  # Change this!
BAUD_RATE = 115200
BEAT_LOG_FILE = 'beat_log.json'

# ==== SERIAL INIT ====
try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    print(f"✅ Serial connected to {SERIAL_PORT}")
except Exception as e:
    ser = None
    print(f"⚠️ Serial error: {e}")

# ==== BEAT LOG FILE INIT ====
if not os.path.exists(BEAT_LOG_FILE):
    with open(BEAT_LOG_FILE, 'w') as f:
        json.dump([], f)

def log_beat(timestamp, energy):
    with open(BEAT_LOG_FILE, 'r+') as f:
        data = json.load(f)
        data.append({'time': timestamp, 'energy': energy})
        f.seek(0)
        json.dump(data, f, indent=2)

# ==== AUDIO BUFFER ====
buffer = np.zeros(BLOCK_SIZE)

def audio_callback(indata, frames, time, status):
    global buffer
    if status:
        print("⚠️", status)
    audio_data = indata[:, 0]
    buffer = np.roll(buffer, -len(audio_data))
    buffer[-len(audio_data):] = audio_data

stream = sd.InputStream(callback=audio_callback, channels=1, samplerate=SAMPLE_RATE)
stream.start()

# ==== BEAT ANALYSIS ====
latest_onset = np.zeros(1)
latest_beats = []
latest_energy = 0.0

def audio_analyzer():
    global latest_onset, latest_beats, latest_energy
    while True:
        data = buffer.copy()
        onset_env = librosa.onset.onset_strength(y=data, sr=SAMPLE_RATE)
        if np.max(onset_env) == 0:
            time.sleep(BLOCK_DURATION)
            continue

        onset_data = onset_env / np.max(onset_env)
        tempo, beats = librosa.beat.beat_track(y=data, sr=SAMPLE_RATE)
        beat_times = librosa.frames_to_time(beats, sr=SAMPLE_RATE)

        latest_onset = onset_data
        latest_beats = beat_times
        latest_energy = float(np.max(onset_data))

        for bt in beat_times:
            idx = min(int(bt * len(onset_data) / BLOCK_DURATION), len(onset_data) - 1)
            energy = onset_data[idx]
            if ser:
                msg = f"BEAT:{bt:.2f}:{energy:.2f}\n"
                ser.write(msg.encode())
            log_beat(bt, float(energy))

        time.sleep(BLOCK_DURATION)

threading.Thread(target=audio_analyzer, daemon=True).start()

# ==== GUI & VISUALIZATION ====
app = QtWidgets.QApplication([])
win = pg.GraphicsLayoutWidget(title="🎧 Real-Time Beat & Energy Visualization")
plot = win.addPlot(title="Onset Energy")
curve = plot.plot(pen='y')
beat_lines = []

plot.setYRange(0, 1.2)
plot.setXRange(0, BLOCK_DURATION)
plot.setLabel('left', 'Energy')
plot.setLabel('bottom', 'Time', 's')

def update_plot():
    global latest_onset, latest_beats, beat_lines

    if len(latest_onset) < 2:
        return

    curve.setData(np.linspace(0, BLOCK_DURATION, len(latest_onset)), latest_onset)

    # Remove old beat lines
    for line in beat_lines:
        plot.removeItem(line)
    beat_lines = []

    # Add new beat lines
    for bt in latest_beats:
        line = pg.InfiniteLine(pos=bt, angle=90, pen=pg.mkPen('r', width=1))
        beat_lines.append(line)
        plot.addItem(line)
        
timer = pg.QtCore.QTimer()
timer.timeout.connect(update_plot)
timer.start(int(BLOCK_DURATION * 1000))

win.show()
sys.exit(app.exec())

