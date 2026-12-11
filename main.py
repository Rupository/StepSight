from setup import initialize, take_snapshot, read_aloud, get_approx_height, notify_proximity, in_motion, read_stepcount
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
stepcount_prev = read_stepcount()
stair_stepcount_checkpoint = read_stepcount()
height_prev = 0 # height in metres
nearest_threshold = 1.5 # m

def track_environment():

    global label_prev
    label = get_label()
    
    if label == 'STAIRS':
        read_aloud("Stairs lie ahead. Please mind your step.")
        if label != label_prev:
            stair_stepcount_checkpoint = read_stepcount()
        elif label == label_prev and in_motion():
            curr_stepcount = read_stepcount()
            delta = curr_stepcount - stair_stepcount_checkpoint
            read_aloud(f"{delta} steps taken.")

    if label == label_prev:
        return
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
    print(nearest)
    if nearest <= nearest_threshold:
        notify_proximity()        
    
if __name__ == "__main__":
    initialize()
    while True:
        take_snapshot()
        track_nearby()
        track_environment()
    
