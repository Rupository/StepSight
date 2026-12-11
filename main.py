from setup import initialize, take_snapshot, read_aloud, read_pressure, notify_proximity
from inference import get_label, get_depth_center

messages = {
    'STAIRS':    "Stairs lie ahead. Please mind your step.",
    'LIFT':      "You're in front of an elevator, mind the doors before entering.",
    'OPEN':      "You're in an outdoor space.",
    'ROOM':      "You're inside a room.",
    'CORRIDOR':  "You're inside a corridor.",
    'PATH':      "You're on a path.",
    'CLASSROOM': "You are inside a classroom.",
    'BATHROOM':  "You are inside a bathroom.",
    'WALL':      "You are facing a wall.",
    'DOOR':      "You are at a door.",
}

label_prev = ''

nearest_threshold = 0.2 # m

def track_environment():
    label = get_label()

    if label == label_prev:
        return
    
    if label == 'STAIRS':
        read_aloud("Stairs lie ahead. Please mind your step.")
    elif label == 'LIFT':
        read_aloud("You're in front of an elevator, mind the doors before entering.")
    elif label == 'OPEN':
        read_aloud("You're in an outdoor space.")
    elif label == 'ROOM':
        read_aloud("You're inside a room.")
    elif label == 'CORRIDOR':
        read_aloud("You're inside a corridor.")
    elif label == 'PATH':
        read_aloud("You're on a path.")
    elif label == 'CLASSROOM':
        read_aloud("You are inside a classroom.")
    elif label == 'BATHROOM':
        read_aloud("You are inside a bathroom.")
    elif label == 'WALL':
        read_aloud("You are facing a wall.")
    elif label == 'DOOR':
        read_aloud("You are at a door.")

    label_prev = label

def track_nearby():
    nearest = get_depth_center()
    if nearest > nearest_threshold:
        notify_proximity()
    
if __name__ == "__main__":
    initialize()
    while True:
        take_snapshot()
        print(get_depth_center())
        #notify_proximity()
        #track_environment()
    
