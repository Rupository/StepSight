from any_llm import decide
from any_llm.types.decide import Choice
from datauri import DataURI
from PIL import Image, ImageOps

DECISION_BASE = "http://localhost:9931/v1"

LABELS = {
    "ROOM" : "An closed indoor space enclosed by walls",
    "OPEN" : "An outdoor space with buildings, trees and skies",
    "CORRIDOR" : "An hallway or corridor with walls on both sides",
    "PATH": "An outdoor road or path",
    "STAIRS" : "A set of one or more distinct steps",
    "LIFT" : "An elevator or lift lobby with buttons or silver doors",
    "OTHER": "Hazy or unable to choose"

}

def get_label():
    img = Image.open("curr_snap.jpeg")
    img.draft("RGB", (384, 256)) 
    img = ImageOps.exif_transpose(img)
    img.thumbnail((384, 256))
    img.save("curr_snap_small.jpeg", "JPEG", quality=80)

    uri = str(DataURI.from_file("curr_snap_small.jpeg"))

    result = decide(
        "llamacpp:d1-omni",
        "Snapshot from a phone camera.",
        {
            "scene": Choice(
                instructions="Which of the labels best describe the image?",
                criteria=LABELS,
            )
        },
        images=[uri],
        api_base=DECISION_BASE,
    )

    return result.choices["scene"].choice