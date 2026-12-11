import time
import threading
from setup import initialize, take_snapshot, read_aloud, get_approx_height, notify_proximity, in_motion, read_stepcount, get_direction
from inference import get_label, get_depth_center

message_map = {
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
direction_prev = get_direction()
in_motion_prev = in_motion()
stepcount_prev = read_stepcount()
stair_stepcount_checkpoint = read_stepcount()
height_prev = get_approx_height()
nearest_threshold = 1.5 # m

def track_environment():
    global stair_stepcount_checkpoint
    global label_prev

    label_curr = get_label()
    
    if label_curr == 'STAIRS':
        #read_aloud("Stairs lie ahead. Please mind your step.")
        if label_curr != label_prev:
            stair_stepcount_checkpoint = read_stepcount()
        elif label_curr == label_prev and in_motion():
            stepcount_curr = read_stepcount()
            delta = stepcount_curr - stair_stepcount_checkpoint
            read_aloud(f"{delta} steps taken on stairs.")

    if label_curr == label_prev:
        return
    
    if label_curr != 'OTHER': read_aloud(message_map[label_curr])
    label_prev = label_curr

def track_nearby():
    nearest = get_depth_center()
    print(nearest)
    if nearest <= nearest_threshold:
        notify_proximity() 

def environment_worker():
    while True:
        try:
            track_environment()   # opens curr_snap.jpeg whenever it's ready
        except Exception as e:
            print("env:", e)      # truncated-decode / crash containment
        time.sleep(0.1)

    
if __name__ == "__main__":
    initialize()

    take_snapshot()
    threading.Thread(target=environment_worker, daemon=True).start()

    while True:
        in_motion_curr = in_motion()
        height_curr = get_approx_height()
        stepcount_curr = read_stepcount()
        direction_curr = get_direction()
        
        if in_motion_curr and not in_motion_prev:
            stepcount_prev = read_stepcount()
        elif not in_motion_curr and in_motion_prev:
            stepcount_curr = read_stepcount()
            delta = stepcount_curr - stepcount_prev
            read_aloud(f"You moved {delta} steps.")

        if abs(height_curr-height_prev) >= 4:
            read_aloud("You have changed floors.")

        if direction_curr != direction_prev:
            read_aloud(f"Facing {direction_curr}.")
            direction_prev = direction_curr

        in_motion_prev = in_motion_curr
        height_prev = height_curr
        
        take_snapshot()
        track_nearby()
    
