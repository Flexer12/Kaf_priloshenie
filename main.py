import sys
import traceback
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QFontDatabase, QIcon
from ui_interface import MainWindow
from camera_controller import CameraController
from arduino_controller import ArduinoController


class CubeSortingApp:
    def __init__(self):
        try:
            self.app = QApplication(sys.argv)

            # Установка стиля приложения в стиле МИРЭА
            self.set_mirea_style()

            self.window = MainWindow()
            self.camera_controller = CameraController()
            self.arduino_controller = ArduinoController()

            self.setup_connections()
            self.setup_ui()
            self.setup_animations()

        except Exception as e:
            print(f"Ошибка при инициализации: {e}")
            traceback.print_exc()
            sys.exit(1)

    def set_mirea_style(self):
        """Установка стиля МИРЭА для всего приложения"""
        style = """
        QMainWindow {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                                      stop: 0 #0055a4, stop: 0.5 #0073e6, stop: 1 #0099ff);
        }

        QWidget {
            background: transparent;
            font-family: "Segoe UI", Arial, sans-serif;
        }
        """
        self.app.setStyleSheet(style)

    def setup_ui(self):
        """Настройка пользовательского интерфейса"""
        self.window.show()
        self.window.log_message("=" * 60)
        self.window.log_message("🚀 СИСТЕМА СОРТИРОВКИ КУБИКОВ - МИРЭА")
        self.window.log_message("🔌 Подключение к Arduino...")
        self.window.log_message("=" * 60)

        # Автоподключение к Arduino через 1 секунду
        QTimer.singleShot(1000, self.auto_connect_arduino)

    def setup_animations(self):
        """Настройка анимаций интерфейса"""
        try:
            # Анимация появления окна
            self.window_animation = QPropertyAnimation(self.window, b"windowOpacity")
            self.window_animation.setDuration(800)
            self.window_animation.setStartValue(0)
            self.window_animation.setEndValue(1)
            self.window_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
            self.window_animation.start()
        except:
            pass

    def setup_connections(self):
        """Настройка соединений между компонентами"""
        try:
            self.window.btnStart.clicked.connect(self.start_sorting)
            self.window.btnStop.clicked.connect(self.stop_sorting)

            self.camera_controller.image_signal.connect(self.window.update_camera_view)
            self.camera_controller.color_detected_signal.connect(self.handle_color_detection)
            self.camera_controller.camera_status_signal.connect(self.window.log_message)

            self.arduino_controller.connection_status_signal.connect(self.window.log_message)
        except Exception as e:
            print(f"Ошибка подключения сигналов: {e}")

    def auto_connect_arduino(self):
        """Автоматическое подключение к Arduino"""
        try:
            self.window.log_message("🔍 Поиск Arduino...")
            if self.arduino_controller.connect_arduino(baudrate=115200):
                self.window.log_message("✅ Arduino готов к работе")
                self.window.animate_connection_success()
            else:
                self.window.log_message("⚠️ Arduino не подключен, работа в режиме заглушки")
        except Exception as e:
            self.window.log_message(f"❌ Ошибка подключения Arduino: {e}")

    def start_sorting(self):
        """Запуск процесса сортировки"""
        try:
            self.window.animate_button_click(self.window.btnStart)

            path_colors = self.window.get_path_colors()

            # ОБНОВЛЕНО: Улучшенная проверка цветов
            # Проверка уникальности цветов (исключая "Не используется")
            used_colors = [color for color in path_colors.values()
                           if color != "Не используется"]

            # Проверяем, что есть хотя бы один активный путь
            if len(used_colors) == 0:
                self.window.log_message("⚠️ Внимание: Все пути отключены!")
                self.window.log_message("⚠️ Выберите хотя бы один цвет для сортировки")
                self.window.animate_error()
                return

            if len(used_colors) != len(set(used_colors)):
                self.window.log_message("❌ Ошибка: Цвета должны быть уникальными!")
                self.window.log_message("⚠️ Пожалуйста, выберите разные цвета для каждого пути")
                self.window.animate_error()
                return

            # Проверяем, что не выбрано больше 4 цветов
            active_paths = sum(1 for color in path_colors.values()
                               if color != "Не используется")
            if active_paths > 4:
                self.window.log_message("❌ Ошибка: Максимум 4 активных пути!")
                self.window.log_message("⚠️ Используйте 'Не используется' для отключения путей")
                self.window.animate_error()
                return

            self.camera_controller.set_path_colors(path_colors)

            if self.camera_controller.start_camera():
                self.window.btnStart.setEnabled(False)
                self.window.btnStop.setEnabled(True)
                self.window.log_message("✅ Сортировка запущена")
                self.window.log_message("📹 Камера активирована")
                self.window.log_message("🎯 Готов к обнаружению кубиков...")

                # ОБНОВЛЕНО: Показываем активные пути
                active_paths_info = []
                for path_num, color in path_colors.items():
                    if color != "Не используется":
                        active_paths_info.append(f"Путь {path_num}: {color}")

                if active_paths_info:
                    self.window.log_message("📋 Активные пути:")
                    for info in active_paths_info:
                        self.window.log_message(f"   • {info}")

                self.window.log_message("🟦 Зона распознавания: зеленый прямоугольник в центре")
                self.window.animate_start_success()
            else:
                self.window.log_message("❌ Ошибка запуска камеры")
                self.window.animate_error()
        except Exception as e:
            self.window.log_message(f"❌ Ошибка запуска сортировки: {e}")
            self.window.animate_error()

    def stop_sorting(self):
        """Остановка процесса сортировки"""
        try:
            self.window.animate_button_click(self.window.btnStop)

            self.camera_controller.stop_camera()
            self.window.btnStart.setEnabled(True)
            self.window.btnStop.setEnabled(False)
            self.window.log_message("⏹️ Сортировка остановлена")
            self.window.log_message("📹 Камера деактивирована")
        except Exception as e:
            self.window.log_message(f"❌ Ошибка остановки сортировки: {e}")

    def handle_color_detection(self, color):
        """Обработка обнаруженного цвета"""
        try:
            path_number = self.camera_controller.get_path_for_color(color)

            if path_number:
                self.window.log_message(f"🎯 Обнаружен {color} кубик -> Направлен на Путь {path_number}")
                self.window.animate_color_detection(color)

                # Отправка команды на Arduino
                if self.arduino_controller.send_path_number(path_number):
                    self.window.log_message(f"📤 Команда отправлена на Arduino: Путь {path_number}")
                else:
                    self.window.log_message("⚠️ Не удалось отправить команду на Arduino")
            else:
                self.window.log_message(f"❓ Обнаружен {color} кубик -> Нет подходящего пути")
        except Exception as e:
            self.window.log_message(f"❌ Ошибка обработки цвета: {e}")

    def run(self):
        """Запуск приложения"""
        try:
            return self.app.exec()
        except Exception as e:
            print(f"Критическая ошибка: {e}")
            traceback.print_exc()
            return 1
        finally:
            self.cleanup()

    def cleanup(self):
        """Очистка ресурсов"""
        try:
            self.camera_controller.stop_camera()
            self.arduino_controller.disconnect_arduino()
        except:
            pass


def main():
    """Главная функция"""
    try:
        app = CubeSortingApp()
        result = app.run()
        sys.exit(result)
    except Exception as e:
        print(f"Фатальная ошибка: {e}")
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()