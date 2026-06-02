import cv2
import numpy as np
from src.utils.helpers import load_image


class PlanProjector:
    def __init__(self, pts_src, pts_dst, plan_path):
        # Матрица трансформации
        self.matrix, _ = cv2.findHomography(pts_src, pts_dst)

        # Загрузка плана
        self.plan_img = load_image(plan_path)
        self.h_p, self.w_p, _ = self.plan_img.shape

        # Матрица накопления
        self.accum_map = np.zeros((self.h_p, self.w_p), dtype=np.float32)

    def project_point(self, x, y):
        p = np.array([x, y, 1], dtype="float32")
        new_p = np.dot(self.matrix, p)
        new_p /= new_p[2]
        return int(new_p[0]), int(new_p[1])

    def update_heatmap(self, px, py):
        if 0 <= px < self.w_p and 0 <= py < self.h_p:
            # УВЕЛИЧИЛИ ИНТЕНСИВНОСТЬ: с 0.5 до 5.0 (чтобы нагревалось мгновенно)
            cv2.circle(self.accum_map, (px, py), 15, 5.0, -1)

    def get_visualized_plan(self):
        if np.max(self.accum_map) == 0:
            return self.plan_img

        # 1. Размытие: для такого разрешения плана (примерно 1000px)
        # лучше поставить ядро (41, 41) или (51, 51)
        map_blurred = cv2.GaussianBlur(self.accum_map, (51, 51), 0)

        # 2. Интенсивность: если карта "синяя", увеличь множитель (например, до 10.0)
        map_norm = np.clip(map_blurred * 10.0, 0, 255).astype(np.uint8)

        heatmap_color = cv2.applyColorMap(map_norm, cv2.COLORMAP_JET)

        # 3. Прозрачность: сделай тепло чуть более прозрачным (0.4),
        # чтобы видеть линии стеллажей под ним
        mask = map_norm > 15
        res = self.plan_img.copy()
        overlay = cv2.addWeighted(res, 0.6, heatmap_color, 0.4, 0)
        res[mask] = overlay[mask]

        return res