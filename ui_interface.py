from PyQt6 import uic
from PyQt6.QtWidgets import QMainWindow, QComboBox, QPushButton, QLabel, QTextEdit
from PyQt6.QtGui import QPixmap, QPainter, QColor
from PyQt6.QtCore import Qt
import random


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        try:
            uic.loadUi('interface.ui', self)
        except Exception as e:
            print(f"Ошибка загрузки UI файла: {e}")
            self.setup_ui_programmatically()
            return

        # Инициализация элементов интерфейса
        self.comboPath1 = self.findChild(QComboBox, 'comboPath1')
        self.comboPath2 = self.findChild(QComboBox, 'comboPath2')
        self.comboPath3 = self.findChild(QComboBox, 'comboPath3')
        self.comboPath4 = self.findChild(QComboBox, 'comboPath4')
        self.btnStart = self.findChild(QPushButton, 'btnStart')
        self.btnStop = self.findChild(QPushButton, 'btnStop')
        self.labelCamera = self.findChild(QLabel, 'labelCamera')
        self.textLog = self.findChild(QTextEdit, 'textLog')

        self.setup_ui()

    def setup_ui_programmatically(self):
        """Создание интерфейса программно если UI файл не загрузился"""
        from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                                     QGridLayout, QLabel, QComboBox,
                                     QPushButton, QTextEdit)

        self.setWindowTitle("Система сортировки кубиков")
        self.setGeometry(100, 100, 800, 700)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # Заголовок
        title_label = QLabel("Настройка цветов путей:")
        title_label.setStyleSheet("font-weight: bold; font-size: 12pt;")
        layout.addWidget(title_label)

        # Сетка для комбобоксов
        grid_layout = QGridLayout()
        layout.addLayout(grid_layout)

        self.comboPath1 = QComboBox()
        self.comboPath2 = QComboBox()
        self.comboPath3 = QComboBox()
        self.comboPath4 = QComboBox()

        grid_layout.addWidget(QLabel("Путь 1:"), 0, 0)
        grid_layout.addWidget(self.comboPath1, 0, 1)
        grid_layout.addWidget(QLabel("Путь 2:"), 0, 2)
        grid_layout.addWidget(self.comboPath2, 0, 3)
        grid_layout.addWidget(QLabel("Путь 3:"), 1, 0)
        grid_layout.addWidget(self.comboPath3, 1, 1)
        grid_layout.addWidget(QLabel("Путь 4:"), 1, 2)
        grid_layout.addWidget(self.comboPath4, 1, 3)

        # Кнопки
        buttons_layout = QHBoxLayout()
        layout.addLayout(buttons_layout)

        self.btnStart = QPushButton("СТАРТ")
        self.btnStop = QPushButton("СТОП")
        self.btnStart.setStyleSheet("font-weight: bold;")
        self.btnStop.setStyleSheet("font-weight: bold;")

        buttons_layout.addWidget(self.btnStart)
        buttons_layout.addWidget(self.btnStop)

        # Камера
        self.labelCamera = QLabel()
        self.labelCamera.setMinimumSize(640, 480)
        self.labelCamera.setMaximumSize(640, 480)
        self.labelCamera.setStyleSheet("background-color: rgb(100, 100, 100); border: 2px solid black;")
        self.labelCamera.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.labelCamera)

        # Лог
        self.textLog = QTextEdit()
        self.textLog.setMaximumHeight(100)
        self.textLog.setStyleSheet("background-color: rgb(240, 240, 240);")
        layout.addWidget(self.textLog)

        self.setup_ui()

    def setup_ui(self):
        """Настройка элементов интерфейса"""
        colors = ["Красный", "Синий", "Белый", "Желтый", "Не используется"]

        for combo in [self.comboPath1, self.comboPath2, self.comboPath3, self.comboPath4]:
            combo.addItems(colors)

        # Установка случайных уникальных цветов для путей
        self.set_random_colors()

        self.btnStop.setEnabled(False)

        # Создаем начальное изображение для камеры
        self.create_initial_camera_view()

    def set_random_colors(self):
        """Установка случайных уникальных цветов для путей"""
        available_colors = ["Красный", "Синий", "Белый", "Желтый"]

        # Выбираем случайные цвета для каждого пути
        selected_colors = random.sample(available_colors, 4)

        # Устанавливаем выбранные цвета в комбобоксы
        self.comboPath1.setCurrentText(selected_colors[0])
        self.comboPath2.setCurrentText(selected_colors[1])
        self.comboPath3.setCurrentText(selected_colors[2])
        self.comboPath4.setCurrentText(selected_colors[3])

        # Логируем выбранные цвета
        self.log_message(f"Автоматически выбраны цвета:")
        self.log_message(f"Путь 1: {selected_colors[0]}")
        self.log_message(f"Путь 2: {selected_colors[1]}")
        self.log_message(f"Путь 3: {selected_colors[2]}")
        self.log_message(f"Путь 4: {selected_colors[3]}")

    def create_initial_camera_view(self):
        """Создание начального изображения для камеры"""
        pixmap = QPixmap(640, 480)
        pixmap.fill(QColor(100, 100, 100))

        painter = QPainter(pixmap)
        painter.setPen(QColor(255, 255, 255))
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "Камера не активирована\nНажмите СТАРТ")
        painter.end()

        self.labelCamera.setPixmap(pixmap)

    def get_path_colors(self):
        """Получить настройки цветов для путей"""
        return {
            1: self.comboPath1.currentText(),
            2: self.comboPath2.currentText(),
            3: self.comboPath3.currentText(),
            4: self.comboPath4.currentText()
        }

    def log_message(self, message):
        """Добавить сообщение в лог"""
        self.textLog.append(f"{message}")
        # Автопрокрутка вниз
        cursor = self.textLog.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        self.textLog.setTextCursor(cursor)

    def update_camera_view(self, pixmap):
        """Обновить изображение с камеры"""
        try:
            self.labelCamera.setPixmap(pixmap)
        except Exception as e:
            print(f"Ошибка обновления камеры: {e}")