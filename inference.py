from any_llm import decide
from any_llm.types.decide import Choice
import tflite_runtime.interpreter as tflite
from datauri import DataURI
from PIL import Image, ImageOps
import cv2 as cv
import numpy as np

DECISION_BASE = "http://localhost:9931/v1"
interpreter = tflite.Interpreter(model_path='model_float16_quant.tflite')
interpreter.allocate_tensors()

LABELS = {
    "ROOM"      : "An closed indoor space enclosed by walls",
    "OPEN"      : "An outdoor space with buildings, trees or skies",
    "CORRIDOR"  : "An hallway or corridor with walls on both sides",
    "PATH"      : "An outdoor road or path",
    "STAIRS"    : "A set of one or more distinct steps",
    "LIFT"      : "An elevator or lift with silver doors, sometimes with buttons on the side",
    "BATHROOM"  : "A bathroom with one or more sinks, toilet stalls or shower stalls",
    "WALL"      : "A large solid wall that lies directly ahead",
    "DOOR"      : "A door that may be open or closed that lies directly ahead",
    "OTHER"     : "Hazy or unable to discern"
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

def get_depth_center():
    image = cv.imread("curr_snap.jpeg")
    input_size = [224,224]

    input_image = cv.resize(image, dsize=(input_size[1], input_size[0]))
    input_image = cv.cvtColor(input_image, cv.COLOR_BGR2RGB)
    input_image = np.expand_dims(input_image, axis=0)
    input_image = input_image.astype(np.float32)
    input_image = input_image / 255.0

    # Inference
    input_details = interpreter.get_input_details()
    interpreter.set_tensor(input_details[0]['index'], input_image)
    interpreter.invoke()

    output_details = interpreter.get_output_details()
    depth_map = interpreter.get_tensor(output_details[0]['index'])
    depth_map = np.squeeze(depth_map)

    '''# Post process - unwanted for true depth values
    depth_map = np.squeeze(depth_map)
    d_min = np.min(depth_map)
    d_max = np.max(depth_map)
    depth_map = (depth_map - d_min) / (d_max - d_min)
    depth_map = depth_map * 255.0
    depth_map = np.asarray(depth_map, dtype="uint8")

    depth_map = depth_map.reshape(input_size[0], input_size[1])'''

    h, w = depth_map.shape[:2]
    return float(depth_map[h // 2, w // 2])