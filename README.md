# Color Counter (OpenCV + HSV)

# Demo video: https://youtu.be/FNCdy6R-BZc

Small computer vision project that detects and counts color passes in real time using a webcam.
It uses HSV masks, a fixed ROI (count area), and a threshold + margin (hysteresis) to avoid double counting.

Detected colors (current setup)
- Yellow
- Blue
- Pink

---

How it works
- Reads frames from the webcam
- Converts each frame to HSV
- Builds a mask per color using predefined HSV ranges
- Counts active pixels inside the ROI
- If pixels go above the threshold, it counts one “pass”
- It waits until pixels drop below (threshold-margin) before allowing the next count

---

Project structure
- `src/app.py` main loop (camera, ROI, counters, events)
- `src/color_detector.py` small helper class for counting + hysteresis
- `src/visualization.py` UI panel + ROI drawing + colored mask overlay
- `output/` generated logs and stats (ignored by git)

---

Requirements
- Python 3
- OpenCV
- NumPy

Install
```bash
pip install -r requirements.txt
```

---

Run
From the project root:
```bash
cd src
python app.py
```

---

Controls
- `q` quit
- `r` reset counters
- `s` save stats (txt)
- `p` pause/resume detection
- `+` / `-` adjust threshold

---

Outputs
The program writes files to `output/`:
- `events_YYYYMMDD_HHMMSS.csv` event log (pass/reset/save)
- `stats_YYYYMMDD_HHMMSS.txt` stats snapshot

---

Setup note
This project is tuned for my physical setup (camera position + lighting). If you run it on a different setup,
you will probably need to adjust:
- HSV ranges in `setup_detectors()`
- ROI constants (`R1, R2, C1, C2`) in `app.py`
- `DEFAULT_THRESHOLD` and `DEFAULT_MARGIN`
