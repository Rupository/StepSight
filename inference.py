from any_llm import decide
from any_llm.types.decide import Choice
from datauri import DataURI
from PIL import Image, ImageOps

DECISION_BASE = "http://localhost:9931/v1"

LABELS = {
    "ROOM" : "An indoor room",
    "OPEN" : "An outdoor space with buildings and trees",
    "CORRIDOR" : "An hallway or corridor with walls",
    "PATH": "An outdoor road or path",
    "STAIRS" : "Stairs or steps",
    "LIFT" : "An elevator or lift lobby with buttons or silver doors",
    "CLASSROOM": "A classroom with chairs, tables and a whiteboard",
    "OTHER": "Does not fit any of the listed categories"

}

def get_label():
    img = Image.open("curr_snap.jpeg")
    img = ImageOps.exif_transpose(img)
    img.thumbnail((512, 384))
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