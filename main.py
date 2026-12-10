from setup import initialize, take_snapshot, read_description 
from inference import get_desc, get_label

def stepsight_flow():
    take_snapshot()
    desc = get_label()
    if desc != 'No changes observed.':
        read_description(desc)

if __name__ == "__main__":
    initialize()
    while True:
        stepsight_flow()
