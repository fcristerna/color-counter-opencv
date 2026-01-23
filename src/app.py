#!/usr/bin/env python3
import cv2
import numpy as np
import datetime
import csv


from color_detector import ColorDetector
from visualizacion import CounterUI, draw_roi, overlay_colored_masks
import os
OUTPUT_DIR = "output"
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

R1, R2 = 250, 920
C1, C2 = 840, 1200

DEFAULT_THRESHOLD = 28000
DEFAULT_MARGIN = 1500
def setup_detectors():
    return [
        ColorDetector(
            "Yellow",
            [10, 80, 80],
            [35, 255, 255],
            (0, 255, 255),
        ),
        ColorDetector(
            "Blue",
            [88, 100, 80],
            [118, 255, 255],
            (255, 0, 0),
        ),
        ColorDetector(
            "Pink",
            [145, 120, 120],
            [170, 255, 255],
            (203, 192, 255),
        ),]

def save_stats(detectors, base_name="stats"):
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = os.path.join(OUTPUT_DIR, f"{base_name}_{ts}.txt")   
    total = sum(d.count for d in detectors)

    with open(fname, "w", encoding="utf-8") as f:
        f.write("COLOR COUNTER STATS\n")
        f.write(f"date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        for d in detectors:
            f.write(f"{d.name:10} : {d.count}\n")
        f.write("\n")
        f.write(f"{'TOTAL':10} : {total}\n")
        if total > 0:
            f.write("\npercentages:\n")
            for d in detectors:
                pct = (d.count / total) * 100
                f.write(f"{d.name:10} : {pct:.2f}%\n")
    print(f"saved: {fname}")
    return fname


def main():
    print("COLOR-BASED OBJECT COUNTER (HSV + ROI)")
    print("keys: q quit | r reset | s save | p pause | + / - threshold")
    print("note: tuned for a specific camera position + lighting")

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("error: could not access camera")
        return

    detectors = setup_detectors()
    ui = CounterUI(detectors)


    threshold = DEFAULT_THRESHOLD
    margin = DEFAULT_MARGIN
    paused = False

    run_ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_name = os.path.join(OUTPUT_DIR, f"events_{run_ts}.csv")
    csv_file = open(csv_name, "w", newline="", encoding="utf-8")
    csv_writer = csv.writer(csv_file)
    csv_writer.writerow(["timestamp", "event", "color", "count", "active_pixels"])

    def log_event(event, color, count, active_pixels):
        ts = datetime.datetime.now().isoformat(timespec="seconds")
        csv_writer.writerow([ts, event, color, count, active_pixels])

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("error: failed to capture frame")
                break

            h, w = frame.shape[:2]
            r1 = max(0, min(R1, h))
            r2 = max(0, min(R2, h))
            c1 = max(0, min(C1, w))
            c2 = max(0, min(C2, w))
            if r2 <= r1 or c2 <= c1:
                r1, r2 = 0, h
                c1, c2 = 0, w

            roi = (c1, r1, c2, r2)
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

            masks = {}
            active_pixels = {}

            if not paused:
                for d in detectors:
                    mask = cv2.inRange(hsv, d.lower, d.upper)
                    masks[d.name] = mask

                    roi_mask = mask[r1:r2, c1:c2]
                    px = cv2.countNonZero(roi_mask)
                    active_pixels[d.name] = px

                    if d.update(px, threshold, margin):
                        t = datetime.datetime.now().strftime("%H:%M:%S")
                        print(f"[{t}] {d.name} pass. total: {d.count}")
                        log_event("color_pass", d.name, d.count, px)
            else:
                for d in detectors:
                    masks[d.name] = np.zeros((h, w), dtype=np.uint8)
                    active_pixels[d.name] = 0

            overlay = overlay_colored_masks(frame, detectors, masks)
            roi_view = overlay[r1:r2, c1:c2]

            frame_view = draw_roi(frame.copy(), roi)
            panel = ui.render()

            if paused:
                cv2.putText(
                    frame_view,
                    "PAUSED",
                    (20, 45),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 0, 255),
                    2,
                )

            cv2.putText(
                frame_view,
                f"threshold: {threshold}",
                (20, h - 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                1,
            )

            cv2.imshow("Video", frame_view)
            cv2.imshow("Mask Overlay", overlay)
            cv2.imshow("Count Area (ROI)", roi_view)
            cv2.imshow("Panel", panel)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord("r"):
                for d in detectors:
                    d.reset()
                log_event("reset", "all", 0, 0)
                print("rese")

            if key == ord("s"):
                save_stats(detectors)
                log_event("save_stats", "all", sum(d.count for d in detectors), 0)
            if key == ord("p"):
                paused = not paused
                print("paused" if paused else "resumed")
            if key == ord("+"):
                threshold = max(5000, threshold - 2000)
                print(f"threshold: {threshold}")
            if key == ord("-"):
                threshold = min(50000, threshold + 2000)
                print(f"threshold: {threshold}")
    finally:
        csv_file.close()
        cap.release()
        cv2.destroyAllWindows()
        print(f"events saved: {csv_name}")



if __name__ == "__main__":
    main()