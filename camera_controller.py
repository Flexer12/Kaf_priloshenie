import cv2
import numpy as np
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtCore import Qt


class CameraController(QThread):
    image_signal = pyqtSignal(QPixmap)
    color_detected_signal = pyqtSignal(str)
    camera_status_signal = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.camera = None
        self.is_running = False
        self.path_colors = {}

        # Параметры зоны распознавания
        self.detection_zone = None
        self.zone_width = 300
        self.zone_height = 300

    def set_path_colors(self, path_colors):
        """Установить цвета для путей"""
        self.path_colors = path_colors
        print(f"Установлены цвета путей: {path_colors}")

    def start_camera(self):
        """Запуск камеры"""
        try:
            self.camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
            if not self.camera.isOpened():
                self.camera_status_signal.emit("Ошибка: Не удалось открыть камеру")
                return False

            # Настройки камеры
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            self.camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            self.camera.set(cv2.CAP_PROP_FPS, 30)
            self.camera.set(cv2.CAP_PROP_AUTOFOCUS, 0)
            self.camera.set(cv2.CAP_PROP_FOCUS, 20)
            self.camera.set(cv2.CAP_PROP_AUTO_WB, 0)
            self.camera.set(cv2.CAP_PROP_WB_TEMPERATURE, 4500)
            self.camera.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0)
            self.camera.set(cv2.CAP_PROP_EXPOSURE, -7)

            self.is_running = True
            self.start()
            self.camera_status_signal.emit("Камера запущена успешно")
            return True

        except Exception as e:
            self.camera_status_signal.emit(f"Ошибка запуска камеры: {str(e)}")
            return False

    def stop_camera(self):
        """Остановка камеры"""
        self.is_running = False
        if self.camera and self.camera.isOpened():
            self.camera.release()
        self.wait(500)
        self.camera_status_signal.emit("Камера остановлена")

    def run(self):
        """Основной цикл обработки кадров"""
        frame_count = 0
        while self.is_running:
            try:
                if self.camera is None or not self.camera.isOpened():
                    break

                ret, frame = self.camera.read()
                if not ret:
                    self.camera_status_signal.emit("Ошибка: Не удалось получить кадр")
                    continue

                # Определяем зону распознавания (центр кадра)
                frame_height, frame_width = frame.shape[:2]
                zone_x = (frame_width - self.zone_width) // 2
                zone_y = (frame_height - self.zone_height) // 2
                self.detection_zone = (zone_x, zone_y, self.zone_width, self.zone_height)

                # Рисуем прямоугольник зоны распознавания на кадре
                frame_with_zone = frame.copy()
                cv2.rectangle(frame_with_zone,
                              (zone_x, zone_y),
                              (zone_x + self.zone_width, zone_y + self.zone_height),
                              (0, 255, 0), 2)  # Зеленый прямоугольник

                # Добавляем текст
                cv2.putText(frame_with_zone, "ZONA RASPOZNAVANIYA",
                            (zone_x, zone_y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

                # Конвертация для отображения в Qt
                rgb_image = cv2.cvtColor(frame_with_zone, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb_image.shape
                bytes_per_line = ch * w

                qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
                pixmap = QPixmap.fromImage(qt_image)

                # Масштабирование для отображения
                scaled_pixmap = pixmap.scaled(640, 480, Qt.AspectRatioMode.KeepAspectRatio)

                self.image_signal.emit(scaled_pixmap)

                # Обнаружение цвета каждые 10 кадров (только в зоне распознавания)
                frame_count += 1
                if frame_count % 10 == 0:
                    # Вырезаем зону распознавания для анализа
                    zone_frame = frame[zone_y:zone_y + self.zone_height,
                                 zone_x:zone_x + self.zone_width]
                    detected_color = self.detect_color(zone_frame)
                    if detected_color != "Неизвестный":
                        self.color_detected_signal.emit(detected_color)

                # Небольшая задержка для стабильности
                self.msleep(30)

            except Exception as e:
                self.camera_status_signal.emit(f"Ошибка в потоке камеры: {str(e)}")
                continue

        self.camera_status_signal.emit("Поток камеры завершен")

    def detect_color(self, frame):
        """Обнаружение цвета кубика на изображении (только в зоне распознавания)"""
        try:
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

            # ОБНОВЛЕНО: Добавлен диапазон для зеленого цвета
            color_ranges = {
                "Красный": [
                    (np.array([0, 120, 70]), np.array([10, 255, 255])),
                    (np.array([170, 120, 70]), np.array([180, 255, 255]))
                ],
                "Синий": [(np.array([100, 120, 70]), np.array([140, 255, 255]))],
                "Зеленый": [(np.array([35, 100, 100]), np.array([85, 255, 255]))],  # ДОБАВЛЕНО
                "Белый": [(np.array([0, 0, 200]), np.array([180, 50, 255]))],
                "Желтый": [(np.array([20, 100, 100]), np.array([30, 255, 255]))]
            }

            max_area = 0
            detected_color = "Неизвестный"

            for color_name, ranges in color_ranges.items():
                total_mask = None
                for lower, upper in ranges:
                    mask = cv2.inRange(hsv, lower, upper)
                    if total_mask is None:
                        total_mask = mask
                    else:
                        total_mask = cv2.bitwise_or(total_mask, mask)

                # Морфологические операции для улучшения маски
                kernel = np.ones((5, 5), np.uint8)
                total_mask = cv2.morphologyEx(total_mask, cv2.MORPH_CLOSE, kernel)
                total_mask = cv2.morphologyEx(total_mask, cv2.MORPH_OPEN, kernel)

                # Поиск контуров
                contours, _ = cv2.findContours(total_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

                for contour in contours:
                    area = cv2.contourArea(contour)
                    if area > 300 and area > max_area:  # Уменьшил минимальную площадь для зоны
                        max_area = area
                        detected_color = color_name

            return detected_color

        except Exception as e:
            print(f"Ошибка обнаружения цвета: {e}")
            return "Неизвестный"

    def get_path_for_color(self, color):
        """Получить номер пути для заданного цвета"""
        for path_num, path_color in self.path_colors.items():
            if path_color == color:
                return path_num
        return None