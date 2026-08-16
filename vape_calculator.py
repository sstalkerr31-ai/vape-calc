#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vape Calculator / Калькулятор вейпера
=======================================

Приложение с графическим интерфейсом (PyQt5, совместимо с PyQt6) на два раздела:

1. "Электрика" — расчёт мощности (P = U^2 / R) и силы тока (I = U / R) по закону Ома.
2. "Самозамес" — расчёт количества VG, PG, ароматизатора и никотина для замеса
   жидкости заданного объёма (в мл и в количестве шприцов).

----------------------------------------------------------------------------------
СБОРКА ПОД WINDOWS (.exe) с помощью PyInstaller
----------------------------------------------------------------------------------
1. Установите Python 3.8+ (https://python.org) и добавьте его в PATH.
2. Установите зависимости:
       pip install PyQt5 pyinstaller
3. В папке со скриптом выполните:
       pyinstaller --noconfirm --onefile --windowed --name VapeCalculator vape_calculator.py
4. Готовый .exe появится в папке dist/VapeCalculator.exe
   (--windowed убирает консольное окно, --onefile собирает всё в один файл)

----------------------------------------------------------------------------------
СБОРКА ПОД ANDROID (.apk) с помощью Buildozer
----------------------------------------------------------------------------------
ВАЖНО: Buildozer/python-for-android официально "из коробки" полноценно
поддерживает Kivy-приложения. Сборка PyQt5-приложений под Android через
Buildozer возможна лишь с неофициальным (экспериментальным) рецептом PyQt5
для python-for-android, требует много места, времени на сборку и не всегда
стабильна. Если вам нужна 100% надёжная сборка под Android — рассмотрите
перенос интерфейса на Kivy/KivyMD. Ниже — инструкция для варианта с PyQt5
"как есть" (может потребовать donations/патчей рецепта под вашу версию p4a).

1. Работайте в Linux (Ubuntu/WSL2). Установите зависимости системы:
       sudo apt update && sudo apt install -y python3-pip build-essential git \
           libssl-dev libffi-dev python3-dev zlib1g-dev
       pip install buildozer cython

2. В папке со скриптом выполните:
       buildozer init
   Это создаст buildozer.spec (либо используйте уже подготовленный buildozer.spec
   из этого проекта — просто скопируйте его рядом со скриптом).

3. Откройте buildozer.spec и укажите:
       requirements = python3,pyqt5
       source.include_exts = py,png,jpg,kv,atlas
       orientation = portrait
       android.api = 33
       android.minapi = 21

4. Соберите APK (для отладки):
       buildozer -v android debug
   Готовый файл появится в bin/*.apk

5. Если сборка с "pyqt5" в requirements падает — попробуйте вариант с
   PySide2/PySide6 (иногда рецепты стабильнее) либо перепишите UI на Kivy.

----------------------------------------------------------------------------------
"""

import sys

# Совместимость с PyQt5 и PyQt6 (используем то, что установлено)
try:
    from PyQt5.QtWidgets import (
        QApplication, QWidget, QMainWindow, QTabWidget, QVBoxLayout,
        QHBoxLayout, QFormLayout, QLabel, QLineEdit, QPushButton,
        QDoubleSpinBox, QSpinBox, QGroupBox, QMessageBox, QScrollArea,
        QSizePolicy, QFrame
    )
    from PyQt5.QtCore import Qt
    from PyQt5.QtGui import QFont
    QT_VARIANT = "PyQt5"
except ImportError:
    from PyQt6.QtWidgets import (
        QApplication, QWidget, QMainWindow, QTabWidget, QVBoxLayout,
        QHBoxLayout, QFormLayout, QLabel, QLineEdit, QPushButton,
        QDoubleSpinBox, QSpinBox, QGroupBox, QMessageBox, QScrollArea,
        QSizePolicy, QFrame
    )
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QFont
    QT_VARIANT = "PyQt6"


# ----------------------------------------------------------------------------
# Общие стили: крупные шрифты и кнопки, удобно и на телефоне, и на компьютере
# ----------------------------------------------------------------------------
APP_STYLESHEET = """
QWidget {
    font-size: 16px;
    background-color: #101418;
    color: #e8eaed;
}
QMainWindow {
    background-color: #101418;
}
QTabWidget::pane {
    border: 1px solid #2a2f36;
    border-radius: 10px;
    top: -1px;
}
QTabBar::tab {
    background: #1a1f26;
    color: #cfd3d8;
    padding: 14px 22px;
    min-width: 140px;
    font-size: 17px;
    font-weight: 600;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    margin-right: 4px;
}
QTabBar::tab:selected {
    background: #2d7dff;
    color: white;
}
QGroupBox {
    border: 1px solid #2a2f36;
    border-radius: 12px;
    margin-top: 18px;
    padding: 14px;
    font-weight: 600;
    font-size: 16px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: #9fc4ff;
}
QLineEdit, QDoubleSpinBox, QSpinBox {
    background-color: #1a1f26;
    border: 2px solid #2a2f36;
    border-radius: 8px;
    padding: 10px;
    font-size: 18px;
    min-height: 26px;
    color: #ffffff;
    selection-background-color: #2d7dff;
}
QLineEdit:focus, QDoubleSpinBox:focus, QSpinBox:focus {
    border: 2px solid #2d7dff;
}
QPushButton {
    background-color: #2d7dff;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 16px;
    font-size: 18px;
    font-weight: 700;
    min-height: 30px;
}
QPushButton:hover {
    background-color: #4a90ff;
}
QPushButton:pressed {
    background-color: #1e63d6;
}
QLabel {
    font-size: 16px;
}
QLabel[role="result"] {
    font-size: 20px;
    font-weight: 700;
    color: #7CFC9E;
    padding: 6px 0;
}
QLabel[role="section"] {
    font-size: 18px;
    font-weight: 700;
    color: #9fc4ff;
    padding-top: 8px;
}
QFrame[role="divider"] {
    background-color: #2a2f36;
    max-height: 1px;
    min-height: 1px;
}
"""


def make_scrollable(inner_widget: QWidget) -> QScrollArea:
    """Оборачивает виджет в QScrollArea, чтобы контент помещался на маленьком
    экране телефона (можно прокручивать)."""
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame if QT_VARIANT == "PyQt6" else QFrame.NoFrame)
    scroll.setWidget(inner_widget)
    return scroll


# ============================================================================
# ВКЛАДКА 1: Калькулятор вейпера (Электрика, закон Ома)
# ============================================================================
class OhmCalculatorTab(QWidget):
    def __init__(self):
        super().__init__()
        self._build_ui()

    def _build_ui(self):
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        title = QLabel("Электрический калькулятор вейпера")
        title.setProperty("role", "section")
        layout.addWidget(title)

        info = QLabel(
            "Расчёт мощности и силы тока по закону Ома:\n"
            "P = U² / R,   I = U / R"
        )
        info.setWordWrap(True)
        layout.addWidget(info)

        # --- Группа ввода ---
        input_group = QGroupBox("Исходные данные")
        form = QFormLayout()
        form.setSpacing(14)

        self.resistance_input = QDoubleSpinBox()
        self.resistance_input.setDecimals(3)
        self.resistance_input.setRange(0.001, 1000.0)
        self.resistance_input.setSingleStep(0.01)
        self.resistance_input.setSuffix(" Ом")
        self.resistance_input.setValue(0.16)  # пример по умолчанию

        self.voltage_input = QDoubleSpinBox()
        self.voltage_input.setDecimals(2)
        self.voltage_input.setRange(0.1, 20.0)
        self.voltage_input.setSingleStep(0.1)
        self.voltage_input.setSuffix(" В")
        self.voltage_input.setValue(4.5)  # пример по умолчанию

        form.addRow("Сопротивление (R):", self.resistance_input)
        form.addRow("Напряжение (U):", self.voltage_input)
        input_group.setLayout(form)
        layout.addWidget(input_group)

        # --- Кнопка расчёта ---
        calc_btn = QPushButton("Рассчитать")
        calc_btn.clicked.connect(self.calculate)
        layout.addWidget(calc_btn)

        # Автоматический пересчёт при изменении значений
        self.resistance_input.valueChanged.connect(self.calculate)
        self.voltage_input.valueChanged.connect(self.calculate)

        # --- Группа результатов ---
        result_group = QGroupBox("Результат")
        result_layout = QFormLayout()
        result_layout.setSpacing(14)

        self.power_result = QLabel("—")
        self.power_result.setProperty("role", "result")
        self.current_result = QLabel("—")
        self.current_result.setProperty("role", "result")

        result_layout.addRow("Мощность (P):", self.power_result)
        result_layout.addRow("Сила тока (I):", self.current_result)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)

        layout.addStretch(1)
        outer_layout.addWidget(make_scrollable(content))

        # Начальный расчёт с дефолтными значениями
        self.calculate()

    def calculate(self):
        r = self.resistance_input.value()
        u = self.voltage_input.value()
        if r <= 0:
            self.power_result.setText("Ошибка: R должно быть > 0")
            self.current_result.setText("—")
            return
        power = (u ** 2) / r
        current = u / r
        self.power_result.setText(f"{power:.2f} Вт")
        self.current_result.setText(f"{current:.2f} А")


# ============================================================================
# ВКЛАДКА 2: Калькулятор самозамеса
# ============================================================================
class MixCalculatorTab(QWidget):
    def __init__(self):
        super().__init__()
        self._build_ui()

    def _build_ui(self):
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        title = QLabel("Калькулятор самозамеса")
        title.setProperty("role", "section")
        layout.addWidget(title)

        info = QLabel(
            "Рассчитывает, сколько VG, PG, ароматизатора и никотина "
            "нужно добавить для получения жидкости заданного объёма."
        )
        info.setWordWrap(True)
        layout.addWidget(info)

        # --- Группа: объём готовой жидкости ---
        volume_group = QGroupBox("Объём готовой жидкости")
        volume_layout = QFormLayout()
        volume_layout.setSpacing(14)

        self.syringe_size_input = QDoubleSpinBox()
        self.syringe_size_input.setDecimals(1)
        self.syringe_size_input.setRange(0.5, 60.0)
        self.syringe_size_input.setSingleStep(0.5)
        self.syringe_size_input.setSuffix(" мл")
        self.syringe_size_input.setValue(5.0)

        self.syringe_count_input = QSpinBox()
        self.syringe_count_input.setRange(1, 200)
        self.syringe_count_input.setValue(1)

        use_syringes_btn = QPushButton("Использовать шприцы для расчёта объёма")
        use_syringes_btn.clicked.connect(self._apply_syringes_to_volume)

        self.total_volume_input = QDoubleSpinBox()
        self.total_volume_input.setDecimals(2)
        self.total_volume_input.setRange(0.5, 5000.0)
        self.total_volume_input.setSingleStep(1.0)
        self.total_volume_input.setSuffix(" мл")
        self.total_volume_input.setValue(5.0)

        volume_layout.addRow("Объём одного шприца:", self.syringe_size_input)
        volume_layout.addRow("Количество шприцов:", self.syringe_count_input)
        volume_layout.addRow(use_syringes_btn)
        volume_layout.addRow("Итоговый объём жидкости:", self.total_volume_input)
        volume_group.setLayout(volume_layout)
        layout.addWidget(volume_group)

        # --- Группа: пропорции VG/PG ---
        ratio_group = QGroupBox("Соотношение VG / PG")
        ratio_layout = QFormLayout()
        ratio_layout.setSpacing(14)

        self.vg_ratio_input = QSpinBox()
        self.vg_ratio_input.setRange(0, 100)
        self.vg_ratio_input.setSuffix(" %")
        self.vg_ratio_input.setValue(70)

        self.pg_ratio_input = QSpinBox()
        self.pg_ratio_input.setRange(0, 100)
        self.pg_ratio_input.setSuffix(" %")
        self.pg_ratio_input.setValue(30)

        # Синхронизация: изменение одного значения автоматически меняет другое,
        # чтобы сумма всегда была равна 100%
        self._syncing_ratio = False
        self.vg_ratio_input.valueChanged.connect(self._sync_vg_changed)
        self.pg_ratio_input.valueChanged.connect(self._sync_pg_changed)

        ratio_layout.addRow("VG (глицерин):", self.vg_ratio_input)
        ratio_layout.addRow("PG (пропиленгликоль):", self.pg_ratio_input)
        ratio_group.setLayout(ratio_layout)
        layout.addWidget(ratio_group)

        # --- Группа: ароматизатор и никотин ---
        flavor_group = QGroupBox("Ароматизатор и никотин")
        flavor_layout = QFormLayout()
        flavor_layout.setSpacing(14)

        self.flavor_percent_input = QDoubleSpinBox()
        self.flavor_percent_input.setDecimals(1)
        self.flavor_percent_input.setRange(0.0, 30.0)
        self.flavor_percent_input.setSingleStep(0.5)
        self.flavor_percent_input.setSuffix(" %")
        self.flavor_percent_input.setValue(10.0)

        self.nic_base_strength_input = QDoubleSpinBox()
        self.nic_base_strength_input.setDecimals(1)
        self.nic_base_strength_input.setRange(0.0, 100.0)
        self.nic_base_strength_input.setSingleStep(1.0)
        self.nic_base_strength_input.setSuffix(" мг/мл")
        self.nic_base_strength_input.setValue(20.0)

        self.target_strength_input = QDoubleSpinBox()
        self.target_strength_input.setDecimals(1)
        self.target_strength_input.setRange(0.0, 50.0)
        self.target_strength_input.setSingleStep(0.5)
        self.target_strength_input.setSuffix(" мг/мл")
        self.target_strength_input.setValue(3.0)

        flavor_layout.addRow("Процент ароматизатора:", self.flavor_percent_input)
        flavor_layout.addRow("Крепость никобустера:", self.nic_base_strength_input)
        flavor_layout.addRow("Желаемая крепость жидкости:", self.target_strength_input)
        flavor_group.setLayout(flavor_layout)
        layout.addWidget(flavor_group)

        # --- Кнопка расчёта ---
        calc_btn = QPushButton("Рассчитать замес")
        calc_btn.clicked.connect(self.calculate)
        layout.addWidget(calc_btn)

        # Автоматический пересчёт при изменении любого значения
        for widget in (
            self.total_volume_input, self.vg_ratio_input, self.pg_ratio_input,
            self.flavor_percent_input, self.nic_base_strength_input,
            self.target_strength_input
        ):
            widget.valueChanged.connect(self.calculate)

        # --- Группа результатов ---
        result_group = QGroupBox("Результат замеса")
        result_layout = QFormLayout()
        result_layout.setSpacing(14)

        self.vg_result = QLabel("—")
        self.vg_result.setProperty("role", "result")
        self.pg_result = QLabel("—")
        self.pg_result.setProperty("role", "result")
        self.flavor_result = QLabel("—")
        self.flavor_result.setProperty("role", "result")
        self.nic_result = QLabel("—")
        self.nic_result.setProperty("role", "result")

        result_layout.addRow("VG (глицерин):", self.vg_result)
        result_layout.addRow("PG (пропиленгликоль):", self.pg_result)
        result_layout.addRow("Ароматизатор:", self.flavor_result)
        result_layout.addRow("Никотин (никобустер):", self.nic_result)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)

        layout.addStretch(1)
        outer_layout.addWidget(make_scrollable(content))

        self.calculate()

    # --- вспомогательные слоты ---
    def _apply_syringes_to_volume(self):
        total = self.syringe_size_input.value() * self.syringe_count_input.value()
        self.total_volume_input.setValue(total)

    def _sync_vg_changed(self, value):
        if self._syncing_ratio:
            return
        self._syncing_ratio = True
        self.pg_ratio_input.setValue(100 - value)
        self._syncing_ratio = False
        self.calculate()

    def _sync_pg_changed(self, value):
        if self._syncing_ratio:
            return
        self._syncing_ratio = True
        self.vg_ratio_input.setValue(100 - value)
        self._syncing_ratio = False
        self.calculate()

    @staticmethod
    def _format_with_syringes(volume_ml: float, syringe_size: float) -> str:
        """Форматирует объём в мл и в количестве шприцов (целых + остаток)."""
        if syringe_size <= 0:
            return f"{volume_ml:.2f} мл"
        full = int(volume_ml // syringe_size)
        remainder = volume_ml - full * syringe_size
        if remainder < 0.005:
            remainder = 0.0
        parts = f"{volume_ml:.2f} мл  ("
        pieces = []
        if full > 0:
            pieces.append(f"{full} шприц(ов) по {syringe_size:.1f} мл")
        if remainder > 0:
            pieces.append(f"+ {remainder:.2f} мл")
        if not pieces:
            pieces.append("0 мл")
        parts += " ".join(pieces) + ")"
        return parts

    def calculate(self):
        total_volume = self.total_volume_input.value()
        vg_pct = self.vg_ratio_input.value()
        pg_pct = self.pg_ratio_input.value()
        flavor_pct = self.flavor_percent_input.value()
        nic_base = self.nic_base_strength_input.value()
        target_strength = self.target_strength_input.value()
        syringe_size = self.syringe_size_input.value()

        if total_volume <= 0:
            self._set_error("Итоговый объём должен быть больше 0")
            return

        # Объём никотина: (желаемая крепость * общий объём) / крепость никобустера
        if target_strength > 0:
            if nic_base <= 0:
                self._set_error("Крепость никобустера должна быть больше 0")
                return
            nic_volume = (target_strength * total_volume) / nic_base
        else:
            nic_volume = 0.0

        # Объём ароматизатора
        flavor_volume = total_volume * (flavor_pct / 100.0)

        # Оставшийся объём делим на VG и PG
        remaining_volume = total_volume - nic_volume - flavor_volume

        if remaining_volume < 0:
            self._set_error(
                "Объём никотина и ароматизатора превышает общий объём жидкости.\n"
                "Уменьшите крепость, процент арома или увеличьте общий объём."
            )
            return

        vg_volume = remaining_volume * (vg_pct / 100.0)
        pg_volume = remaining_volume * (pg_pct / 100.0)

        self.vg_result.setText(self._format_with_syringes(vg_volume, syringe_size))
        self.pg_result.setText(self._format_with_syringes(pg_volume, syringe_size))
        self.flavor_result.setText(self._format_with_syringes(flavor_volume, syringe_size))
        self.nic_result.setText(self._format_with_syringes(nic_volume, syringe_size))

    def _set_error(self, message: str):
        self.vg_result.setText("—")
        self.pg_result.setText("—")
        self.flavor_result.setText("—")
        self.nic_result.setText("—")
        QMessageBox.warning(self, "Ошибка расчёта", message)


# ============================================================================
# Главное окно
# ============================================================================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Калькулятор вейпера")
        self.resize(480, 720)  # удобный размер и под десктоп, и близкий к мобильному

        tabs = QTabWidget()
        tabs.addTab(OhmCalculatorTab(), "⚡ Электрика")
        tabs.addTab(MixCalculatorTab(), "🧪 Самозамес")

        self.setCentralWidget(tabs)


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(APP_STYLESHEET)
    app.setApplicationName("Vape Calculator")

    font = QFont()
    font.setPointSize(11)
    app.setFont(font)

    window = MainWindow()
    window.show()

    sys.exit(app.exec() if QT_VARIANT == "PyQt6" else app.exec_())


if __name__ == "__main__":
    main()
