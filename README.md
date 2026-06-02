# RetailVision AI: Intelligent Video Analytics Suite

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![YOLOv11](https://img.shields.io/badge/Model-YOLOv11m-green.svg)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

An end-to-end Computer Vision solution for retail stores designed to optimize business operations and enhance security. This system transforms raw video footage into actionable business intelligence.

---
## 1. Demo GIF and Dashbord:

![demo_gif.gif](data%2Fdemo_gif.gif)
![img_1.png](docs/img_1.png)
![img_2.png](docs/img_2.png)
---

## 2. System Architecture
![img.png](docs/img.png)

---

## 3. Features:
**1.  Business Analytics (Queue Management)**
* Real-time counting: Monitors checkout zones to detect queue length.
* Service Optimization: Triggers alerts when the number of customers exceeds a predefined threshold.

**2. Security Intelligence (Intrusion Detection)**
* Restricted Areas: Monitors "Staff Only" zones (behind the counter).
* Loitering Detection: Detects suspicious behavior (dwelling) near high-value items.
* Evidence Logging: Automatically saves event data and snapshots to an SQLite database.

**3. Spatial Intelligence (2D Homography)**
* Top-Down Projection: Projects 3D camera coordinates onto a 2D floor plan.
* Heatmaps: Generates accurate activity density maps without perspective distortion, helping to identify "hot" and "cold" zones in the store.

**4. BI Dashboard**
* Interactive Reports: Built with Streamlit to visualize store performance.
* Incident Gallery: Browse through captured security alerts and snapshots.

## 4. Setup:
**1. Clone the repository**
```
git clone https://github.com/SubLieDie/RetailVisionAI.git
cd RetailVisionAI
```

**2. Install dependencies**
```
pip install -r requirements.txt
```

**3. Run the Analytics Engine**
```
python main.py
```
**4. Launch the Dashboard**
```
streamlit run dashboard.py
```
---

# 📁 Project Structure
``src/inference/`` - YOLO model wrappers and tracking logic.

``src/processors/`` - Business logic for queues and loitering.

``src/utils/`` - Homography, image helpers, and calibration tools.

``src/database/`` - SQLite integration and snapshot storage.

``data/`` - Storage for video samples, floor plans, and incident snapshots.

---
## Tech Stack
* **Computer Vision:** Ultralytics YOLOv11m, Supervision
* **Tracking:** ByteTrack
* **Mathematics:** OpenCV, NumPy (Perspective Transformation/Homography)
* **Backend:** SQLite, Python
* **Visualization:** Streamlit, Pandas, Matplotlib

