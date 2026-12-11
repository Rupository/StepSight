import os
import time
import json
import subprocess
import urllib.request
import numpy as np
from scipy.spatial.transform import Rotation
from compassheadinglib import Compass

# [AI Assisted, verify]
def get_direction():
    result = subprocess.run(
                ["termux-sensor", "-s", "Rotation Vector", "-n", "1"],
                capture_output=True, text=True
            )
    data = json.loads(result.stdout)

    x = float(data["Rotation Vector  Non-wakeup"]["values"][0])
    y = float(data["Rotation Vector  Non-wakeup"]["values"][1])
    z = float(data["Rotation Vector  Non-wakeup"]["values"][2])
    w = float(data["Rotation Vector  Non-wakeup"]["values"][3])

    rot = Rotation.from_quat([x, y, z, w])            # Android order (x,y,z,w); auto-normalized
    back = rot.apply([0.0, 0.0, -1.0], inverse=True)   # rear-camera axis -> world ENU
    bearing = np.degrees(np.arctan2(back[0], back[1])) % 360.0   # 0=N, 90=E
    return Compass.findHeading(float(bearing), order=2).name

TTS_file = os.path.expanduser("~/.tts")

def initialize():
    subprocess.run(['pkill', '-f', 'termux-tts-speak'], capture_output=True)
    subprocess.run(['pkill', '-f', 'cat ~/.tts'], capture_output=True)
    time.sleep(0.5)

    if os.path.exists(TTS_file):
        os.remove(TTS_file)
    os.mkfifo(TTS_file)

    subprocess.Popen(
        f'while true; do cat "{TTS_file}"; done | termux-tts-speak',
        shell=True
    )

    subprocess.run(['pkill', '-f', 'llama serve'])
    time.sleep(1)

    subprocess.Popen(
        'llama serve -m d1-omni-600M-Q8_0.gguf --mmproj mmproj-d1-omni-600M-Q8_0.gguf --threads 4 --image-max-tokens 256 -b 1024 -ub 512 --port 9931',
        shell=True
    )
    while True:
        try:
            if urllib.request.urlopen(f'http://127.0.0.1:9931/health', timeout=1).status == 200:
                break
        except Exception:
            time.sleep(1)

    read_aloud("Setup Complete.")

def get_approx_height():
    result = subprocess.run(
        ["termux-sensor", "-s", "lps22hh", "-n", "1"],
        capture_output=True, text=True
    )
    data = json.loads(result.stdout)

    p = float(data["lps22hh Pressure Sensor Non-wakeup"]["values"][0])
    p0 = 1013.25

    h_ft = 145366.45 * (1 - pow((p/p0), 0.190284))
    h_m =  0.3048 * h_ft

    return h_m

def read_stepcount():
    result = subprocess.run(
            ["termux-sensor", "-s", "step_counter", "-n", "1"],
            capture_output=True, text=True
        )
    data = json.loads(result.stdout)

    stepcount = int(data["step_counter  Non-wakeup"]["values"][0])
    return stepcount

def in_motion():
    result = subprocess.run(
                ["termux-sensor", "-s", "step_detector", "-n", "1"],
                capture_output=True, text=True
            )
    data = json.loads(result.stdout)
    if data:
        return True
    else:
        return False

def notify_proximity():
    for _ in range(3):
        subprocess.run(['termux-vibrate', '-d', '600'])
        time.sleep(0.8)

def take_snapshot():
    subprocess.run(['termux-camera-photo', '-c', '0', 'temp_curr_snap.jpeg'])
    os.replace('temp_curr_snap.jpeg', 'curr_snap.jpeg') # atomic operation
    print()
    print("Took snapshot.")

def read_aloud(text:str):
    with open(TTS_file, 'w') as f:
        f.write(text + '\n')
    print()
    print(text)