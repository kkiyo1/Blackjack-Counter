import mss
import numpy as np
import cv2

class ScreenGrabber:
    def __init__(self):
        self.sct = mss.mss()

    def grab_region(self, region=None):
        """
        region: dict(top=100, left=100, width=800, height=600) или None для всего экрана
        """
        if region is None:
            # Берем главный монитор
            monitor = self.sct.monitors[1]
        else:
            monitor = {
                "top": int(region['top']),
                "left": int(region['left']),
                "width": int(region['width']),
                "height": int(region['height'])
            }

        sct_img = self.sct.grab(monitor)
        frame = np.array(sct_img)
        return cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)