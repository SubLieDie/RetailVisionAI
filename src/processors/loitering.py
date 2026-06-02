import time


class LoiteringDetector:
    def __init__(self, threshold_seconds=15, cooldown_seconds=60):
        """
        threshold_seconds: время в секундах, после которого нахождение считается подозрительным
        cooldown_seconds: пауза перед повторной фиксацией того же ID (чтобы не спамить в БД)
        """
        self.threshold = threshold_seconds
        self.cooldown = cooldown_seconds
        self.dwell_times = {}  # {track_id: timestamp_захода}
        self.last_alert_time = {}  # {track_id: timestamp_последнего_алерта}

    def check(self, tracker_ids, is_in_zone):
        """
        tracker_ids: список ID из результатов трекера
        is_in_zone: булев массив (True для объектов, находящихся в целевой зоне)
        Returns: список словарей с алертами [{"id": int, "duration": int}, ...]
        """
        alerts = []
        current_time = time.time()

        for i, tid in enumerate(tracker_ids):
            if tid is None:
                continue

            if is_in_zone[i]:
                # Если объект зашел в зону первый раз — фиксируем время
                if tid not in self.dwell_times:
                    self.dwell_times[tid] = current_time

                # Считаем длительность нахождения
                duration = current_time - self.dwell_times[tid]

                # Проверяем превышение порога
                if duration > self.threshold:
                    last_alert = self.last_alert_time.get(tid, 0)
                    # Проверяем, не слали ли мы алерт по этому ID слишком часто
                    if current_time - last_alert > self.cooldown:
                        alerts.append({
                            "id": int(tid),
                            "duration": int(duration)
                        })
                        self.last_alert_time[tid] = current_time
            else:
                # Если объект вышел из зоны — сбрасываем его таймер
                if tid in self.dwell_times:
                    del self.dwell_times[tid]
                # Опционально: удаляем из истории алертов при выходе,
                # чтобы при повторном заходе сразу сработала логика cooldown
                if tid in self.last_alert_time and current_time - self.last_alert_time[tid] > self.cooldown:
                    del self.last_alert_time[tid]

        # Очистка словаря от "мертвых" ID, которых больше нет в кадре
        # (чтобы словарь не разрастался бесконечно)
        active_ids = set(tracker_ids)
        for tid in list(self.dwell_times.keys()):
            if tid not in active_ids:
                del self.dwell_times[tid]

        return alerts