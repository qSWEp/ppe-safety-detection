import logging
import time

import cv2

from ppe_detection import config
from ppe_detection.camera import Camera

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S UTC",
)
# Here make all log times in UTC
logging.Formatter.converter = time.gmtime
logger = logging.getLogger(__name__)


# Open all cameras in config and put each one in the right list
def open_cameras():
    online = []
    unavailable = []
    for source, location in config.CAMERAS.items():
        camera = Camera(source, location)
        if camera.open():
            online.append(camera)
        else:
            unavailable.append(camera)

    # Here stop if no camera is working
    if not online:
        raise RuntimeError("No camera is online")

    logger.info(f"Cameras online [{len(online)}] unavailable [{len(unavailable)}]")
    return online, unavailable


# Run the online cameras until I press the exit key or all cameras go offline
def run(cameras):
    while cameras:
        # Here use a copy of the list because we may remove a camera from it
        for camera in list(cameras):
            ret, frame = camera.read()
            if not ret:
                # Here remove the camera if reconnect fails
                if not camera.reconnect():
                    cameras.remove(camera)
                continue

            if camera.should_sample():
                pass  # Here YOLO will analyze the frame later

            cv2.imshow(f"Camera {camera.camera_id}", frame)

        if cv2.waitKey(1) & 0xFF == ord(config.EXIT_KEY):
            logger.info("Exit key pressed")
            break


# Open the cameras and run them then always close everything at the end
def main():
    cameras, unavailable = open_cameras()
    try:
        run(cameras)
    finally:
        for camera in cameras:
            camera.release()
        cv2.destroyAllWindows()


# Here run main only if I run this file directly
if __name__ == "__main__":
    main()