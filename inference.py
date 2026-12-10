from any_llm import decide
from any_llm.types.decide import Choice
from datauri import DataURI
from PIL import Image

DECISION_BASE = "http://localhost:9931/v1"

LABELS = {
    "ROOM" : "An indoor room.",
    "OPEN" : "An outdoor, open space.",
    "PATH" : "An indoor/outdoor path like a corridor or a road",
    "STAIRS" : "Stairs or a stairwell leading up or down",
    "ELEVATOR" : "An elevator lobby",
    #"OTHER": "Does not fit any of the listed categories"

}

def get_label():
    img = Image.open("curr_snap.jpeg")
    img.thumbnail((512, 512))
    img.save("curr_snap_small.jpeg", "JPEG", quality=80)

    uri = str(DataURI.from_file("curr_snap_small.jpeg"))

    result = decide(
        "llamacpp:d1-omni",
        "Snapshot from a phone camera.",
        {
            "scene": Choice(
                instructions="Assign one of these labels to the image.",
                criteria=LABELS,
            )
        },
        images=[uri],
        api_base=DECISION_BASE,
    )

    return result.choices["scene"].choice