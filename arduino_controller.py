import serial
import serial.tools.list_ports
from PyQt6.QtCore import QObject, pyqtSignal
import time


class ArduinoController(QObject):
    connection_status_signal = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.serial_connection = None
        self.is_connected = False

    def connect_arduino(self, port=None, baudrate=115200):
        """Подключение к Arduino"""
        try:
            if port is None:
                # Автопоиск Arduino
                ports = serial.tools.list_ports.comports()
                arduino_ports = []

                for p in ports:
                    # Проверяем различные признаки Arduino
                    if ('Arduino' in p.description or
                            'CH340' in p.description or
                            'USB Serial' in p.description or
                            'USB2.0-Serial' in p.description):
                        arduino_ports.append(p.device)

                if not arduino_ports:
                    self.connection_status_signal.emit("Arduino не найден")
                    return False

                port = arduino_ports[0]
                print(f"Найден Arduino на порту: {port}")

            self.serial_connection = serial.Serial(port, baudrate, timeout=1)
            time.sleep(2)  # Ожидание инициализации Arduino

            # Проверка подключения
            if self.serial_connection.is_open:
                self.is_connected = True
                self.connection_status_signal.emit(f"✅ Подключено к Arduino: {port}")
                print(f"Успешное подключение к Arduino на порту {port}, скорость {baudrate}")
                return True
            else:
                self.connection_status_signal.emit("❌ Не удалось открыть порт")
                return False

        except Exception as e:
            self.connection_status_signal.emit(f"❌ Ошибка подключения: {str(e)}")
            print(f"Ошибка подключения к Arduino: {e}")
            return False

    def disconnect_arduino(self):
        """Отключение от Arduino"""
        try:
            if self.serial_connection and self.serial_connection.is_open:
                self.serial_connection.close()
            self.is_connected = False
            self.connection_status_signal.emit("🔌 Отключено от Arduino")
        except Exception as e:
            self.connection_status_signal.emit(f"❌ Ошибка отключения: {str(e)}")

    def send_path_number(self, path_number):
        """Отправка номера пути на Arduino"""
        if not self.is_connected or not self.serial_connection:
            self.connection_status_signal.emit("❌ Нет подключения к Arduino")
            return False

        try:
            # Отправляем номер пути как строку с символом новой строки
            command = f"{path_number}"
            self.serial_connection.write(command.encode())
            self.serial_connection.flush()  # Ожидаем отправки всех данных

            print(f"📤 Отправлено на Arduino: {path_number}")
            self.connection_status_signal.emit(f"📤 Отправлена команда на путь: {path_number}")
            return True

        except Exception as e:
            self.connection_status_signal.emit(f"❌ Ошибка отправки: {str(e)}")
            print(f"Ошибка отправки на Arduino: {e}")
            return False

    def read_from_arduino(self):
        """Чтение данных от Arduino"""
        if not self.is_connected or not self.serial_connection:
            return None

        try:
            if self.serial_connection.in_waiting > 0:
                data = self.serial_connection.readline().decode().strip()
                return data
        except Exception as e:
            print(f"Ошибка чтения из Arduino: {e}")

        return None

    def test_connection(self):
        """Тестирование соединения с Arduino"""
        if not self.is_connected:
            return False

        try:
            # Отправляем тестовую команду
            self.serial_connection.write(b"TEST\n")
            time.sleep(0.1)

            # Пытаемся прочитать ответ
            response = self.read_from_arduino()
            if response:
                print(f"Тест соединения: Arduino ответил - {response}")
                return True
            else:
                print("Тест соединения: Arduino не ответил")
                return False

        except Exception as e:
            print(f"Ошибка тестирования соединения: {e}")
            return False