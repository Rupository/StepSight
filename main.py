from setup import initialize, take_snapshot, read_aloud, read_pressure
from inference import get_label

z_changing = False
label_prev = "LALALA"
p_curr = read_pressure()
p_prev = p_curr


def stepsight_flow():
    global label_prev, z_changing

    take_snapshot()
    label = get_label()
    print(label, label_prev)

    if label == label_prev and not z_changing:
        pass
    elif label == 'STAIRS' and not z_changing:
        read_aloud("You're at the stairs. Please mind your step.")
    elif label == 'LIFT' and not z_changing:
        read_aloud("You're in front of the lift. Please mind your step.")
    elif label == 'STAIRS' and z_changing:
            read_aloud("You're going down the stairs.")
    elif label == 'LIFT' and z_changing:
        read_aloud("You're going down the stairs.")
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
    
    label_prev = label


if __name__ == "__main__":
    initialize()
    while True:
        p_curr = read_pressure()

        delta_p = abs(p_curr - p_prev)

        if delta_p > 5:
            z_changing = True
        else:
            z_changing = False

        stepsight_flow()
        p_prev = p_curr
