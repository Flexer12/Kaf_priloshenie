from PyQt6 import uic
from PyQt6.QtWidgets import (QMainWindow, QComboBox, QPushButton, QLabel,
                             QTextEdit, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QWidget, QSizePolicy)
from PyQt6.QtGui import QPixmap, QPainter, QColor, QFont, QLinearGradient, QPalette
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtProperty, QTimer
import random


class AnimatedLabel(QLabel):
    def __init__(self, text=""):
        super().__init__(text)
        self._opacity = 1.0

    def get_opacity(self):
        return self._opacity

    def set_opacity(self, value):
        self._opacity = value
        self.setStyleSheet(f"color: rgba(255, 255, 255, {int(value * 255)});")

    opacity = pyqtProperty(float, get_opacity, set_opacity)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # Установка размера и заголовка
        self.setWindowTitle("🧩 Система сортировки кубиков - МИРЭА")
        self.setMinimumSize(1000, 800)

        try:
            uic.loadUi('interface.ui', self)
        except Exception as e:
            print(f"Ошибка загрузки UI файла: {e}")
            self.setup_ui_programmatically()

        self.setup_ui()
        self.setup_styles()
        self.setup_animations()

    def setup_ui_programmatically(self):
        """Создание интерфейса программно"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Главный layout
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(30, 30, 30, 30)
        central_widget.setLayout(main_layout)

        # Заголовок МИРЭА
        title_label = QLabel("🧩 СИСТЕМА СОРТИРОВКИ КУБИКОВ")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 26px;
                font-weight: bold;
                padding: 20px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0055a4, stop:0.5 #0073e6, stop:1 #0099ff);
                border-radius: 15px;
                border: 3px solid #003366;
            }
        """)
        main_layout.addWidget(title_label)

        # Подзаголовок МИРЭА
        subtitle_label = QLabel("МИРЭА - Российский технологический университет")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle_label.setStyleSheet("""
            QLabel {
                color: #e6f2ff;
                font-size: 14px;
                font-weight: bold;
                padding: 5px;
                background: #003366;
                border-radius: 8px;
                border: 1px solid #0055a4;
            }
        """)
        main_layout.addWidget(subtitle_label)

        # Сетка для комбобоксов
        grid_layout = QGridLayout()
        grid_layout.setSpacing(15)

        # Создаем комбобоксы и подписи
        self.comboPath1 = self.create_mirea_combobox()
        self.comboPath2 = self.create_mirea_combobox()
        self.comboPath3 = self.create_mirea_combobox()
        self.comboPath4 = self.create_mirea_combobox()

        # Добавляем подписи и комбобоксы в сетку
        paths_info = [
            ("🔷 Путь 1:", self.comboPath1),
            ("🔹 Путь 2:", self.comboPath2),
            ("🌀 Путь 3:", self.comboPath3),
            ("💠 Путь 4:", self.comboPath4)
        ]

        for i, (label_text, combo) in enumerate(paths_info):
            label = QLabel(label_text)
            label.setStyleSheet("""
                QLabel {
                    color: white;
                    font-size: 14px;
                    font-weight: bold;
                    padding: 10px;
                    background: #0073e6;
                    border-radius: 8px;
                    border: 2px solid #0055a4;
                }
            """)
            grid_layout.addWidget(label, i // 2, (i % 2) * 2)
            grid_layout.addWidget(combo, i // 2, (i % 2) * 2 + 1)

        main_layout.addLayout(grid_layout)

        # Кнопки
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(20)

        self.btnStart = self.create_mirea_button("🚀 ЗАПУСК СИСТЕМЫ", "#0066cc", "#0088ff")
        self.btnStop = self.create_mirea_button("⏹️ ОСТАНОВКА", "#cc0000", "#ff3333")
        self.btnStop.setEnabled(False)

        buttons_layout.addWidget(self.btnStart)
        buttons_layout.addWidget(self.btnStop)
        main_layout.addLayout(buttons_layout)

        # Камера
        self.labelCamera = QLabel()
        self.labelCamera.setMinimumSize(640, 480)
        self.labelCamera.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.labelCamera.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #003366, stop:1 #0055a4);
                border: 3px solid #0073e6;
                border-radius: 10px;
                color: #e6f2ff;
                font-size: 16px;
                font-weight: bold;
            }
        """)
        main_layout.addWidget(self.labelCamera)

        # Лог
        log_label = QLabel("ЛОГ")
        log_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 16px;
                font-weight: bold;
                padding: 8px;
                background: #0055a4;
                border-radius: 8px;
                border: 2px solid #0073e6;
            }
        """)
        main_layout.addWidget(log_label)

        self.textLog = QTextEdit()
        self.textLog.setMaximumHeight(150)
        self.textLog.setStyleSheet("""
            QTextEdit {
                background-color: #00264d;
                border: 2px solid #0055a4;
                border-radius: 8px;
                color: #e6f2ff;
                font-size: 12px;
                padding: 10px;
                selection-background-color: #0073e6;
            }
            QScrollBar:vertical {
                background: #003366;
                width: 15px;
                border-radius: 7px;
            }
            QScrollBar::handle:vertical {
                background: #0073e6;
                border-radius: 7px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background: #0099ff;
            }
        """)
        main_layout.addWidget(self.textLog)

    def create_mirea_combobox(self):
        """Создание комбобокса в стиле МИРЭА"""
        combo = QComboBox()
        combo.setStyleSheet("""
            QComboBox {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0055a4, stop:1 #003366);
                border: 2px solid #0073e6;
                border-radius: 8px;
                padding: 10px;
                color: white;
                font-size: 12px;
                font-weight: bold;
                min-width: 140px;
            }
            QComboBox:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0073e6, stop:1 #0055a4);
                border: 2px solid #0099ff;
            }
            QComboBox::drop-down {
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 25px;
                border-left: 2px solid #0073e6;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid white;
                width: 0px;
                height: 0px;
            }
            QComboBox QAbstractItemView {
                background: #003366;
                border: 2px solid #0073e6;
                selection-background-color: #0055a4;
                color: white;
                font-weight: bold;
            }
        """)
        return combo

    def create_mirea_button(self, text, color1, color2):
        """Создание кнопки в стиле МИРЭА"""
        button = QPushButton(text)
        button.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {color1}, stop:1 {color2});
                color: white;
                border: none;
                border-radius: 12px;
                padding: 15px 25px;
                font-size: 14px;
                font-weight: bold;
                min-width: 200px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {color2}, stop:1 {color1});
                border: 2px solid #e6f2ff;
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #003366, stop:1 #0055a4);
            }}
            QPushButton:disabled {{
                background: #666666;
                color: #cccccc;
                border: 2px solid #999999;
            }}
        """)
        return button

    def setup_ui(self):
        """Настройка элементов интерфейса"""
        # ОБНОВЛЕНО: Добавлен зеленый цвет
        colors = ["🔴 Красный", "🔵 Синий", "🟢 Зеленый", "⚪ Белый", "🟡 Желтый", "⚫ Не используется"]

        for combo in [self.comboPath1, self.comboPath2, self.comboPath3, self.comboPath4]:
            combo.addItems(colors)

        # Установка случайных уникальных цветов для путей
        self.set_random_colors()

        # Создаем начальное изображение для камеры
        self.create_initial_camera_view()

    def setup_styles(self):
        """Установка стилей для окна"""
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #001a33, stop: 0.5 #003366, stop: 1 #0055a4);
            }
        """)

    def setup_animations(self):
        """Настройка анимаций"""
        self.animations = []

    def set_random_colors(self):
        """Установка случайных уникальных цветов для путей"""
        # ОБНОВЛЕНО: Добавлен зеленый цвет в доступные
        available_colors = ["🔴 Красный", "🔵 Синий", "🟢 Зеленый", "⚪ Белый", "🟡 Желтый"]

        # Выбираем случайные цвета для каждого пути
        # Если доступных цветов меньше 4, используем все доступные
        num_to_select = min(4, len(available_colors))
        selected_colors = random.sample(available_colors, num_to_select)

        # Если выбрали меньше 4 цветов, добавляем "Не используется"
        while len(selected_colors) < 4:
            selected_colors.append("⚫ Не используется")

        # Устанавливаем выбранные цвета в комбобоксы
        self.comboPath1.setCurrentText(selected_colors[0])
        self.comboPath2.setCurrentText(selected_colors[1])
        self.comboPath3.setCurrentText(selected_colors[2])
        self.comboPath4.setCurrentText(selected_colors[3])

        # Логируем выбранные цвета
        self.log_message("🎨 Автоматически выбраны цвета:")
        self.log_message(f"   🔷 {selected_colors[0]}")
        self.log_message(f"   🔹 {selected_colors[1]}")
        self.log_message(f"   🌀 {selected_colors[2]}")
        self.log_message(f"   💠 {selected_colors[3]}")

    def create_initial_camera_view(self):
        """Создание начального изображения для камеры"""
        pixmap = QPixmap(640, 480)
        # Градиентный фон в стиле МИРЭА
        gradient = QLinearGradient(0, 0, 640, 480)
        gradient.setColorAt(0, QColor(0, 85, 164))  # Синий МИРЭА
        gradient.setColorAt(1, QColor(0, 51, 102))  # Темно-синий

        painter = QPainter(pixmap)
        painter.fillRect(pixmap.rect(), gradient)

        painter.setPen(QColor(255, 255, 255))
        painter.setFont(QFont("Arial", 16, QFont.Weight.Bold))

        # ОБНОВЛЕНО: Добавлен зеленый цвет в текст
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter,
                         "📷 СИСТЕМА распознования\n\n"
                         "🔴 🔵 🟢 ⚪ 🟡\n"
                         "Доступные цвета\n\n"
                         "🚀 Нажмите 'ЗАПУСК СИСТЕМЫ'\n"
                         "для активации камеры")

        # Добавляем логотип МИРЭА (текстовый)
        painter.setFont(QFont("Arial", 10))
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignHCenter,
                         "МИРЭА - Российский технологический университет")

        painter.end()

        self.labelCamera.setPixmap(pixmap)

    def get_path_colors(self):
        """Получить настройки цветов для путей"""
        # ОБНОВЛЕНО: Добавлено отображение зеленого цвета
        color_map = {
            "🔴 Красный": "Красный",
            "🔵 Синий": "Синий",
            "🟢 Зеленый": "Зеленый",  # ДОБАВЛЕНО
            "⚪ Белый": "Белый",
            "🟡 Желтый": "Желтый",
            "⚫ Не используется": "Не используется"
        }

        return {
            1: color_map.get(self.comboPath1.currentText(), "Не используется"),
            2: color_map.get(self.comboPath2.currentText(), "Не используется"),
            3: color_map.get(self.comboPath3.currentText(), "Не используется"),
            4: color_map.get(self.comboPath4.currentText(), "Не используется")
        }

    def log_message(self, message):
        """Добавить сообщение в лог"""
        self.textLog.append(f"🕒 {message}")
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

    def check_color_availability(self, color_to_check):
        """Проверка, доступен ли цвет для выбора (не занят другими путями)"""
        color_map = {
            "🔴 Красный": "Красный",
            "🔵 Синий": "Синий",
            "🟢 Зеленый": "Зеленый",
            "⚪ Белый": "Белый",
            "🟡 Желтый": "Желтый",
            "⚫ Не используется": "Не используется"
        }

        selected_colors = []
        for combo in [self.comboPath1, self.comboPath2, self.comboPath3, self.comboPath4]:
            color_text = combo.currentText()
            color_name = color_map.get(color_text, "")
            if color_name != "Не используется":
                selected_colors.append(color_name)

        return color_map.get(color_to_check, "") not in selected_colors

    # Анимации в стиле МИРЭА
    def animate_button_click(self, button):
        """Анимация нажатия кнопки"""
        try:
            animation = QPropertyAnimation(button, b"geometry")
            animation.setDuration(200)
            animation.setStartValue(button.geometry())
            animation.setEndValue(button.geometry().adjusted(-2, -2, 4, 4))
            animation.setEasingCurve(QEasingCurve.Type.OutBack)
            animation.start()
        except:
            pass

    def animate_connection_success(self):
        """Анимация успешного подключения"""
        try:
            for combo in [self.comboPath1, self.comboPath2, self.comboPath3, self.comboPath4]:
                animation = QPropertyAnimation(combo, b"geometry")
                animation.setDuration(500)
                animation.setStartValue(combo.geometry())
                animation.setEndValue(combo.geometry().adjusted(0, -5, 0, 5))
                animation.setEasingCurve(QEasingCurve.Type.OutBounce)
                animation.start()
        except:
            pass

    def animate_start_success(self):
        """Анимация успешного запуска"""
        try:
            animation = QPropertyAnimation(self.labelCamera, b"geometry")
            animation.setDuration(1000)
            animation.setStartValue(self.labelCamera.geometry())
            animation.setEndValue(self.labelCamera.geometry().adjusted(-10, -10, 20, 20))
            animation.setEasingCurve(QEasingCurve.Type.OutElastic)
            animation.start()
        except:
            pass

    def animate_error(self):
        """Анимация ошибки"""
        try:
            animation = QPropertyAnimation(self, b"windowOpacity")
            animation.setDuration(200)
            animation.setKeyValueAt(0, 1)
            animation.setKeyValueAt(0.2, 0.7)
            animation.setKeyValueAt(0.4, 1)
            animation.setKeyValueAt(0.6, 0.7)
            animation.setKeyValueAt(0.8, 1)
            animation.setKeyValueAt(1, 1)
            animation.start()
        except:
            pass

    def animate_color_detection(self, color):
        """Анимация обнаружения цвета"""
        try:
            # ОБНОВЛЕНО: Добавлен зеленый цвет
            color_map = {
                "Красный": "#ff4444",
                "Синий": "#0073e6",
                "Зеленый": "#44ff44",  # ДОБАВЛЕНО
                "Белый": "#ffffff",
                "Желтый": "#ffcc00"
            }

            flash_color = color_map.get(color, "#0073e6")

            original_style = self.labelCamera.styleSheet()
            self.labelCamera.setStyleSheet(f"""
                QLabel {{
                    background: {flash_color};
                    border: 3px solid {flash_color};
                    border-radius: 10px;
                }}
            """)

            QTimer.singleShot(300, lambda: self.labelCamera.setStyleSheet(original_style))
        except:
            pass