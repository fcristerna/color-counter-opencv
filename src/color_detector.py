import numpy as np


class ColorDetector:
    def __init__(self, name, lower_hsv, upper_hsv, bgr):
        self.name = name
        self.lower = np.array(lower_hsv, dtype=np.uint8)
        self.upper = np.array(upper_hsv, dtype=np.uint8)
        self.bgr = tuple(int(x) for x in bgr)

        self.count = 0
        self.ready = True   # flag used to detect entry or exit of objects
        self.last_pixels = 0

    def update(self, active_pixels, threshold, margin):
        self.last_pixels = int(active_pixels)

        if self.ready and active_pixels > threshold:   # (object entering roi)
            self.count += 1
            self.ready = False
            return True

        if (not self.ready) and active_pixels < (threshold - margin):    # fully left roi 
            self.ready = True

        return False

    def reset(self):
        self.count = 0
        self.ready = True
        self.last_pixels = 0

    def colorize(self, mask):
        h, w = mask.shape[:2]
        out = np.zeros((h, w, 3), dtype=np.uint8)
        out[mask > 0] = self.bgr
        return out