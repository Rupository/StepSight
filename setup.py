import os
import time
import json
import subprocess
import urllib.request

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

def read_pressure():
    result = subprocess.run(
        ["termux-sensor", "-s", "lps22hh", "-n", "1"],
        capture_output=True, text=True
    )
    data = json.loads(result.stdout)
    return float(data["lps22hh Pressure Sensor Non-wakeup"]["values"][0])

def vibrate_beep():
    for _ in range(3):
        vib = subprocess.Popen(['termux-vibrate', '-d', '1000'])
        snd = subprocess.Popen(['termux-media-player', 'play', 'beep.mp3'])
        vib.wait()
        snd.wait()
        time.sleep(0.2)

def take_snapshot():
    subprocess.run(['termux-camera-photo', '-c', '0', 'curr_snap.jpeg'])
    print()
    print("Took snapshot.")

def read_aloud(text:str):
    with open(TTS_file, 'w') as f:
        f.write(text + '\n')
    print()
    print(text)