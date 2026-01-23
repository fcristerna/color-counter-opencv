import cv2
import numpy as np
import datetime


class CounterUI:
    def __init__(self, detectors, width=520, height=520):
        self.detectors = detectors
        self.width = width
        self.height = height
        self.base = self._base_panel()

    def _base_panel(self):
        panel = np.zeros((self.height, self.width, 3), np.uint8)
        panel[:] = (40, 40, 40)

        cv2.putText(
            panel,
            "COLOR COUNTER",
            (20, 40),
            cv2.FONT_HERSHEY_COMPLEX,
            1,
            (0, 255, 255),
            2,
        )

        cv2.line(panel, (20, 60), (self.width - 20, 60), (100, 100, 100), 2)
        cv2.line(
            panel,
            (20, self.height - 80),
            (self.width - 20, self.height - 80),
            (100, 100, 100),
            2,
        )

        cv2.putText(
            panel,
            "q quit | r reset | s save | p pause | +/- threshold",
            (20, self.height - 55),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (200, 200, 200),
            1,
        )

        cv2.putText(
            panel,
            "Luis F Cristerna",
            (20, self.height - 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (150, 150, 150),
            1,
        )

        return panel

    def render(self):
        panel = self.base.copy()

        t = datetime.datetime.now().strftime("%H:%M:%S")
        cv2.putText(panel, t, (self.width - 120, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)

        y0 = 110
        step = 90

        for i, d in enumerate(self.detectors):
            y = y0 + i * step
            self._row(panel, d, 20, y)

        total = sum(d.count for d in self.detectors)

        # keep total above the bottom divider so it never overlaps instructions
        total_y = self.height - 105

        cv2.putText(
            panel,
            f"TOTAL: {total}",
            (20, total_y),
            cv2.FONT_HERSHEY_COMPLEX,
            0.8,
            (0, 255, 255),
            2,
        )

        return panel

    def _row(self, panel, d, x, y):
        cv2.putText(panel, d.name, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.75, d.bgr, 2)
        cv2.putText(panel, f"{d.count:03d}", (x + 140, y), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2)

        bar_x = x + 230
        bar_y = y - 18
        bar_w = 220
        bar_h = 22

        cv2.rectangle(panel, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), (60, 60, 60), -1)

        if d.last_pixels > 0:
            pct = min(d.last_pixels / 35000.0, 1.0)
            fill = int(bar_w * pct)
            cv2.rectangle(panel, (bar_x, bar_y), (bar_x + fill, bar_y + bar_h), d.bgr, -1)

        cv2.rectangle(panel, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), (100, 100, 100), 1)

        dot_x = x + 485
        dot = (0, 255, 0) if d.ready else (0, 0, 255)
        cv2.circle(panel, (dot_x, y - 6), 6, dot, -1)


def draw_roi(frame, roi):
    x1, y1, x2, y2 = roi

    cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 255), 2)
    cv2.putText(frame, "Count Area", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    L = 20
    T = 3
    g = (0, 255, 0)

    cv2.line(frame, (x1, y1), (x1 + L, y1), g, T)
    cv2.line(frame, (x1, y1), (x1, y1 + L), g, T)

    cv2.line(frame, (x2, y1), (x2 - L, y1), g, T)
    cv2.line(frame, (x2, y1), (x2, y1 + L), g, T)

    cv2.line(frame, (x1, y2), (x1 + L, y2), g, T)
    cv2.line(frame, (x1, y2), (x1, y2 - L), g, T)

    cv2.line(frame, (x2, y2), (x2 - L, y2), g, T)
    cv2.line(frame, (x2, y2), (x2, y2 - L), g, T)

    return frame


def overlay_colored_masks(frame, detectors, masks):
    out = np.zeros_like(frame)

    for d in detectors:
        mask = masks.get(d.name)
        if mask is None:
            continue
        out = cv2.add(out, d.colorize(mask))

    return out