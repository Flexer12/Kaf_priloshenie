import sys
import traceback
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer
from ui_interface import MainWindow
from camera_controller import CameraController
from arduino_controller import ArduinoController


class CubeSortingApp:
    def __init__(self):
        try:
            self.app = QApplication(sys.argv)
            self.window = MainWindow()
            self.camera_controller = CameraController()
            self.arduino_controller = ArduinoController()

            self.setup_connections()
            self.setup_ui()

        except Exception as e:
            print(f"Ошибка при инициализации: {e}")
            traceback.print_exc()
            sys.exit(1)

    def setup_ui(self):
        """Настройка пользовательского интерфейса"""
        self.window.show()
        self.window.log_message("=" * 50)
        self.window.log_message("Система сортировки кубиков запущена")
        self.window.log_message("🔌 Подключение к Arduino...")
        self.window.log_message("=" * 50)

        # Автоподключение к Arduino через 1 секунду
        QTimer.singleShot(1000, self.auto_connect_arduino)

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
            else:
                self.window.log_message("⚠️ Arduino не подключен, работа в режиме заглушки")
        except Exception as e:
            self.window.log_message(f"❌ Ошибка подключения Arduino: {e}")

    def start_sorting(self):
        """Запуск процесса сортировки"""
        try:
            path_colors = self.window.get_path_colors()

            # Проверка уникальности цветов
            used_colors = [color for color in path_colors.values() if color != "Не используется"]
            if len(used_colors) != len(set(used_colors)):
                self.window.log_message("❌ Ошибка: Цвета должны быть уникальными!")
                self.window.log_message("⚠️ Пожалуйста, выберите разные цвета для каждого пути")
                return

            self.camera_controller.set_path_colors(path_colors)

            if self.camera_controller.start_camera():
                self.window.btnStart.setEnabled(False)
                self.window.btnStop.setEnabled(True)
                self.window.log_message("✅ Сортировка запущена")
                self.window.log_message("📹 Камера активирована")
                self.window.log_message("🎯 Готов к обнаружению кубиков...")
                self.window.log_message("🟢 Зона распознавания: зеленый прямоугольник в центре")
            else:
                self.window.log_message("❌ Ошибка запуска камеры")
        except Exception as e:
            self.window.log_message(f"❌ Ошибка запуска сортировки: {e}")

    def stop_sorting(self):
        """Остановка процесса сортировки"""
        try:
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