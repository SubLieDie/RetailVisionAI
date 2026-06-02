import cv2
import numpy as np
import time
import supervision as sv

from src.inference.engine import InferenceEngine
from src.database.events_db import EventsDB
from src.processors.loitering import LoiteringDetector
from src.utils.homography import PlanProjector

# --- КОНФИГУРАЦИЯ ---
# 1. Координаты зон (настраиваются под конкретное видео)
QUEUE_ZONE_POLY = np.array([[183, 213], [362, 134], [415, 172], [323, 273]])  # Зона очереди (Зеленая)
STAFF_ONLY_POLY = np.array([[520, 168], [544, 111], [610, 133], [601, 192]])  # Запретная зона (Красная)

# 2. Точки для гомографии (результаты работы калибратора)
PTS_SRC = np.array([[451, 99], [568, 130], [566, 358], [147, 331]], dtype='float32')
PTS_DST = np.array([[548, 78], [739, 79], [812, 480], [493, 520]], dtype='float32')

# 3. Бизнес-пороги
QUEUE_THRESHOLD = 1  # Алерт при > 1 чел. в очереди
INTRUSION_THRESHOLD = 2  # Алерт при > 2 сек. нахождения в красной зоней
COOLDOWN = 10  # Задержка между записями в БД одного типа (сек)


def main():
    # Инициализация систем
    engine = InferenceEngine(model_path='models/yolo11m.pt')
    db = EventsDB()
    projector = PlanProjector(PTS_SRC, PTS_DST, "data/floor_plan.png")

    # Детекторы времени нахождения
    intrusion_detector = LoiteringDetector(threshold_seconds=INTRUSION_THRESHOLD, cooldown_seconds=COOLDOWN)

    cap = cv2.VideoCapture("data/store_test.mp4")
    if not cap.isOpened():
        print("Ошибка: Видео не найдено!")
        return

    # Инструменты Supervision для аналитики и отрисовки
    queue_zone = sv.PolygonZone(polygon=QUEUE_ZONE_POLY)
    staff_zone = sv.PolygonZone(polygon=STAFF_ONLY_POLY)

    q_zone_annotator = sv.PolygonZoneAnnotator(zone=queue_zone, color=sv.Color.GREEN, thickness=2)
    s_zone_annotator = sv.PolygonZoneAnnotator(zone=staff_zone, color=sv.Color.RED, thickness=2)

    box_annotator = sv.BoxAnnotator()
    label_annotator = sv.LabelAnnotator()

    last_q_alert_time = 0
    print("RetailVision AI запущен. Нажми 'Q' для выхода, 'S' для сохранения кадра.")

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: break

        # 1. Инференс (Детекция + Трекинг)
        results = engine.get_results(frame)
        if results.boxes.id is None:
            cv2.imshow("Retail Analytics", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'): break
            continue

        detections = sv.Detections.from_ultralytics(results)
        detections = detections[detections.class_id == 0]
        tracker_ids = detections.tracker_id

        annotated_frame = frame.copy()

        # 2. Логика Очереди
        is_in_queue = queue_zone.trigger(detections=detections)
        q_count = sum(is_in_queue)
        if q_count > QUEUE_THRESHOLD:
            if time.time() - last_q_alert_time > COOLDOWN:
                db.log_event("HIGH_QUEUE", int(q_count), frame=annotated_frame)
                last_q_alert_time = time.time()
            cv2.putText(annotated_frame, f"QUEUE OVERLOAD: {q_count}", (50, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)

        # 3. Логика Проникновения
        is_in_staff = staff_zone.trigger(detections=detections)
        intrusions = intrusion_detector.check(tracker_ids, is_in_staff)
        for alert in intrusions:
            db.log_event("UNAUTHORIZED_ACCESS", alert['duration'], frame=annotated_frame)
            print(f"!!! SECURITY BREACH: ID {alert['id']} за прилавком!")

        # 4. Проекция на 2D план и обновление тепловой карты
        for i, tid in enumerate(tracker_ids):
            x1, y1, x2, y2 = detections.xyxy[i]

            # НОГИ: берем центр по горизонтали и САМЫЙ НИЗ по вертикали
            foot_x = int((x1 + x2) / 2)
            foot_y = int(y2)

            px, py = projector.project_point(foot_x, foot_y)
            projector.update_heatmap(px, py)

        # 5. Отрисовка элементов на кадре
        annotated_frame = q_zone_annotator.annotate(scene=annotated_frame)
        annotated_frame = s_zone_annotator.annotate(scene=annotated_frame)
        annotated_frame = box_annotator.annotate(scene=annotated_frame, detections=detections)

        labels = [f"ID: {tid}" for tid in tracker_ids]
        annotated_frame = label_annotator.annotate(scene=annotated_frame, detections=detections, labels=labels)

        # 6. Вывод результатов
        cv2.imshow("Retail Analytics", annotated_frame)
        cv2.imshow("2D Floor Plan Analytics", projector.get_visualized_plan())

        # Обработка клавиш
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            db.log_event("MANUAL_SAVE", 0, frame=annotated_frame)
            print("Кадр сохранен вручную.")

    cap.release()
    cv2.destroyAllWindows()
    db.close()


if __name__ == "__main__":
    main()