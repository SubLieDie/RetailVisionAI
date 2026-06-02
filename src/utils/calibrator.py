import cv2
import numpy as np
import os


def load_image_unicode(path):
    with open(path, "rb") as f:
        return cv2.imdecode(np.frombuffer(f.read(), dtype=np.uint8), cv2.IMREAD_COLOR)


def get_points(image, title):
    points = []

    def click_event(event, x, y, flags, params):
        if event == cv2.EVENT_LBUTTONDOWN:
            points.append([x, y])
            cv2.circle(image, (x, y), 5, (0, 0, 255), -1)
            cv2.putText(image, str(len(points)), (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            cv2.imshow(title, image)
            if len(points) == 4:
                print(f"--- 4 точки для {title} получены!")

    cv2.imshow(title, image)
    cv2.setMouseCallback(title, click_event)
    print(f"\nИнструкция для [{title}]:")
    print("1. Кликни 4 точки на ПОЛУ (Верх-Лев, Верх-Прав, Низ-Прав, Низ-Лев).")
    print("2. После 4-го клика нажми ЛЮБУЮ КЛАВИШУ на клавиатуре.\n")
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    return points


def run_calibration():
    # 1. Находим корень проекта (на две папки выше, чем этот скрипт)
    script_dir = os.path.dirname(os.path.abspath(__file__))  # это src/utils
    root_dir = os.path.dirname(os.path.dirname(script_dir))  # это корень проекта

    video_path = os.path.join(root_dir, "data", "store_test.mp4")
    plan_path = os.path.join(root_dir, "data", "floor_plan.png")

    print(f"Проверка файла видео: {video_path}")
    if not os.path.exists(video_path):
        print(f"ОШИБКА: Видео не найдено по пути {video_path}")
        return

    # 2. Открываем видео
    cap = cv2.VideoCapture(video_path)
    ret, frame = cap.read()
    cap.release()

    if not ret or frame is None:
        print("ОШИБКА: OpenCV не смог открыть видео. Возможно, путь содержит кириллицу.")
        print("Попробуй временно переместить проект в папку C:/RetailProject/")
        return

    # 3. Получаем точки с видео
    pts_src = get_points(frame.copy(), "VIDEO_FRAME")

    # 4. Получаем точки с плана
    if not os.path.exists(plan_path):
        print(f"Предупреждение: План {plan_path} не найден. Создаю белое окно.")
        plan_img = np.ones((800, 600, 3), dtype=np.uint8) * 255
    else:
        plan_img = load_image_unicode(plan_path)

    pts_dst = get_points(plan_img.copy(), "PLAN_VIEW")

    # 5. Вывод результата
    if len(pts_src) == 4 and len(pts_dst) == 4:
        print("\n" + "=" * 50)
        print("СКОПИРУЙ ЭТИ ДАННЫЕ В CONFIG ТВОЕГО MAIN.PY:")
        print("=" * 50)
        print(f"PTS_SRC = np.array({pts_src}, dtype='float32')")
        print(f"PTS_DST = np.array({pts_dst}, dtype='float32')")
        print("=" * 50)
    else:
        print("Ошибка: Выбрано не 4 точки!")


if __name__ == "__main__":
    run_calibration()