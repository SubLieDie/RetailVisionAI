from ultralytics import YOLO

class InferenceEngine:
    def __init__(self, model_path='models/yolo11m.pt'):
        self.model = YOLO(model_path)

    def get_results(self, frame):
        results = self.model.track(
            source=frame,
            persist=True,
            conf=0.35,
            iou=0.5,
            tracker="custom_tracker.yaml",
            verbose=False
        )
        return results[0]