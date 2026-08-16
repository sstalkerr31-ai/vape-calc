#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vape Calculator / Калькулятор вейпера (версия на Kivy)
========================================================

ВАЖНО: файл должен называться main.py — Buildozer по умолчанию ищет именно
этот файл как точку входа приложения.

Два раздела в TabbedPanel:
1. "⚡ Электрика" — закон Ома: P = U²/R, I = U/R.
2. "🧪 Самозамес" — расчёт VG, PG, ароматизатора и никотина под нужный объём.

Почему Kivy, а не PyQt5: Buildozer/python-for-android официально и стабильно
поддерживает именно Kivy-приложения (requirements = python3,kivy). Сборка
PyQt5 через Buildozer падает, потому что рабочего p4a-рецепта для PyQt5 нет —
именно это вы увидели в логе GitHub Actions (build-android упал на этапе
сборки нативных зависимостей).

----------------------------------------------------------------------------------
СБОРКА ПОД WINDOWS (.exe) с помощью PyInstaller
----------------------------------------------------------------------------------
1. Установите Python 3.9–3.11.
2. Установите зависимости:
       pip install "kivy[base]" kivy_deps.sdl2 kivy_deps.glew pyinstaller
   (kivy_deps нужны только на Windows — это DLL-обвязка SDL2/GLEW для Kivy)
3. Соберите exe:
       pyinstaller --noconfirm --onefile --windowed --name VapeCalculator ^
           --icon=vapecalc.ico main.py
4. Готовый файл — dist\\VapeCalculator.exe
   Если при запуске exe ругается на "no window provider" — пересоберите без
   --onefile (--onedir) и убедитесь, что kivy_deps.sdl2/glew установлены
   ДО сборки.

----------------------------------------------------------------------------------
СБОРКА ПОД ANDROID (.apk) с помощью Buildozer
----------------------------------------------------------------------------------
1. Ubuntu (или GitHub Actions ubuntu-22.04, см. build.yml):
       pip install buildozer cython
2. В buildozer.spec должно быть:
       requirements = python3,kivy
3. Соберите:
       buildozer -v android debug
   Готовый .apk будет в bin/*.apk

----------------------------------------------------------------------------------
"""

import os
os.environ.setdefault("KIVY_NO_ARGS", "1")

from kivy.app import App
from kivy.lang import Builder
from kivy.factory import Factory
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.metrics import dp
from kivy.core.window import Window

# Тёмный фон окна (на десктопе); на Android фон задаёт наш BoxLayout
Window.clearcolor = (0.06, 0.08, 0.10, 1)


# ----------------------------------------------------------------------------
# KV-разметка: стилизованные переиспользуемые виджеты (крупные шрифты, тёмная
# тема, скруглённые углы) — аналог QSS-стилей из версии на PyQt.
# ----------------------------------------------------------------------------
KV = """
<StyledInput@TextInput>:
    multiline: False
    font_size: '19sp'
    padding: [14, 14, 14, 14]
    background_color: 0, 0, 0, 0
    foreground_color: 1, 1, 1, 1
    hint_text_color: 0.5, 0.55, 0.6, 1
    cursor_color: 0.18, 0.49, 1, 1
    selection_color: 0.18, 0.49, 1, 0.4
    size_hint_y: None
    height: '48dp'
    canvas.before:
        Color:
            rgba: 0.10, 0.12, 0.15, 1
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [8]
        Color:
            rgba: (0.18, 0.49, 1, 1) if self.focus else (0.16, 0.18, 0.21, 1)
        Line:
            rounded_rectangle: (self.x, self.y, self.width, self.height, 8)
            width: 1.4

<FieldLabel@Label>:
    font_size: '16sp'
    color: 0.85, 0.88, 0.92, 1
    size_hint_y: None
    height: '46dp'
    halign: 'left'
    valign: 'middle'
    text_size: self.size

<SectionLabel@Label>:
    font_size: '19sp'
    bold: True
    color: 0.62, 0.77, 1, 1
    size_hint_y: None
    height: '32dp'
    halign: 'left'
    valign: 'middle'
    text_size: self.size

<HintLabel@Label>:
    font_size: '14sp'
    color: 0.65, 0.68, 0.72, 1
    size_hint_y: None
    height: self.texture_size[1] + dp(6)
    halign: 'left'
    valign: 'middle'
    text_size: self.width, None

<ResultValueLabel@Label>:
    font_size: '20sp'
    bold: True
    color: 0.49, 0.99, 0.62, 1
    size_hint_y: None
    height: '40dp'
    halign: 'right'
    valign: 'middle'
    text_size: self.size

<BigButton@Button>:
    font_size: '18sp'
    bold: True
    size_hint_y: None
    height: '54dp'
    background_normal: ''
    background_down: ''
    background_color: 0.18, 0.49, 1, 1
    color: 1, 1, 1, 1

<CardBox@BoxLayout>:
    orientation: 'vertical'
    size_hint_y: None
    height: self.minimum_height
    padding: '16dp'
    spacing: '12dp'
    canvas.before:
        Color:
            rgba: 0.10, 0.12, 0.15, 1
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [14]
"""
Builder.load_string(KV)

StyledInput = Factory.StyledInput
FieldLabel = Factory.FieldLabel
SectionLabel = Factory.SectionLabel
HintLabel = Factory.HintLabel
ResultValueLabel = Factory.ResultValueLabel
BigButton = Factory.BigButton
CardBox = Factory.CardBox


def show_error_popup(title: str, message: str):
    content = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
    lbl = Label(text=message, color=(1, 1, 1, 1), font_size="16sp")
    lbl.text_size = (dp(280), None)
    close_btn = BigButton(text="Понятно")
    content.add_widget(lbl)
    content.add_widget(close_btn)

    popup = Popup(
        title=title,
        content=content,
        size_hint=(None, None),
        size=(dp(320), dp(220)),
        background_color=(0.08, 0.09, 0.11, 0.97),
    )
    close_btn.bind(on_release=popup.dismiss)
    popup.open()


def safe_float(text: str, default: float = 0.0) -> float:
    """Безопасно парсит число из текстового поля (запятая тоже допускается)."""
    if not text:
        return default
    try:
        return float(text.replace(",", "."))
    except ValueError:
        return default


def format_with_syringes(volume_ml: float, syringe_size: float) -> str:
    """Форматирует объём в мл и в количестве шприцов (целых + остаток)."""
    if syringe_size <= 0:
        return f"{volume_ml:.2f} мл"
    full = int(volume_ml // syringe_size)
    remainder = volume_ml - full * syringe_size
    if remainder < 0.005:
        remainder = 0.0
    pieces = []
    if full > 0:
        pieces.append(f"{full} шприц(ов) по {syringe_size:.1f} мл")
    if remainder > 0:
        pieces.append(f"+ {remainder:.2f} мл")
    if not pieces:
        pieces.append("0 мл")
    return f"{volume_ml:.2f} мл  (" + " ".join(pieces) + ")"


def add_row(container: GridLayout, label_text: str, widget):
    container.add_widget(FieldLabel(text=label_text))
    container.add_widget(widget)


# ============================================================================
# ВКЛАДКА 1: Калькулятор вейпера (Электрика, закон Ома)
# ============================================================================
class OhmTab(ScrollView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.do_scroll_x = False

        root = BoxLayout(orientation="vertical", size_hint_y=None,
                          padding=dp(18), spacing=dp(16))
        root.bind(minimum_height=root.setter("height"))

        root.add_widget(SectionLabel(text="Электрический калькулятор вейпера"))
        root.add_widget(HintLabel(
            text="Расчёт мощности и силы тока по закону Ома:\n"
                 "P = U² / R,   I = U / R"
        ))

        # --- Карточка ввода ---
        input_card = CardBox()
        input_card.add_widget(SectionLabel(text="Исходные данные", font_size="17sp"))

        grid = GridLayout(cols=2, size_hint_y=None, spacing=dp(10), row_default_height=dp(48))
        grid.bind(minimum_height=grid.setter("height"))

        self.resistance_input = StyledInput(text="0.16", input_filter="float")
        self.voltage_input = StyledInput(text="4.5", input_filter="float")

        add_row(grid, "Сопротивление R (Ом):", self.resistance_input)
        add_row(grid, "Напряжение U (В):", self.voltage_input)
        input_card.add_widget(grid)
        root.add_widget(input_card)

        # --- Кнопка расчёта ---
        calc_btn = BigButton(text="Рассчитать")
        calc_btn.bind(on_release=lambda *_: self.calculate())
        root.add_widget(calc_btn)

        # Автопересчёт при вводе
        self.resistance_input.bind(text=lambda *_: self.calculate())
        self.voltage_input.bind(text=lambda *_: self.calculate())

        # --- Карточка результата ---
        result_card = CardBox()
        result_card.add_widget(SectionLabel(text="Результат", font_size="17sp"))

        result_grid = GridLayout(cols=2, size_hint_y=None, spacing=dp(10), row_default_height=dp(40))
        result_grid.bind(minimum_height=result_grid.setter("height"))

        self.power_result = ResultValueLabel(text="—")
        self.current_result = ResultValueLabel(text="—")

        result_grid.add_widget(FieldLabel(text="Мощность (P):"))
        result_grid.add_widget(self.power_result)
        result_grid.add_widget(FieldLabel(text="Сила тока (I):"))
        result_grid.add_widget(self.current_result)

        result_card.add_widget(result_grid)
        root.add_widget(result_card)

        self.add_widget(root)
        self.calculate()

    def calculate(self):
        r = safe_float(self.resistance_input.text)
        u = safe_float(self.voltage_input.text)
        if r <= 0:
            self.power_result.text = "Ошибка: R > 0"
            self.current_result.text = "—"
            return
        power = (u ** 2) / r
        current = u / r
        self.power_result.text = f"{power:.2f} Вт"
        self.current_result.text = f"{current:.2f} А"


# ============================================================================
# ВКЛАДКА 2: Калькулятор самозамеса
# ============================================================================
class MixTab(ScrollView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.do_scroll_x = False
        self._syncing_ratio = False

        root = BoxLayout(orientation="vertical", size_hint_y=None,
                          padding=dp(18), spacing=dp(16))
        root.bind(minimum_height=root.setter("height"))

        root.add_widget(SectionLabel(text="Калькулятор самозамеса"))
        root.add_widget(HintLabel(
            text="Рассчитывает, сколько VG, PG, ароматизатора и никотина "
                 "нужно добавить для получения жидкости заданного объёма."
        ))

        # --- Карточка: объём готовой жидкости ---
        volume_card = CardBox()
        volume_card.add_widget(SectionLabel(text="Объём готовой жидкости", font_size="17sp"))

        vol_grid = GridLayout(cols=2, size_hint_y=None, spacing=dp(10), row_default_height=dp(48))
        vol_grid.bind(minimum_height=vol_grid.setter("height"))

        self.syringe_size_input = StyledInput(text="5.0", input_filter="float")
        self.syringe_count_input = StyledInput(text="1", input_filter="int")

        add_row(vol_grid, "Объём одного шприца (мл):", self.syringe_size_input)
        add_row(vol_grid, "Количество шприцов:", self.syringe_count_input)
        volume_card.add_widget(vol_grid)

        use_syringes_btn = BigButton(text="Использовать шприцы для расчёта объёма")
        use_syringes_btn.bind(on_release=lambda *_: self._apply_syringes_to_volume())
        volume_card.add_widget(use_syringes_btn)

        total_row = GridLayout(cols=2, size_hint_y=None, spacing=dp(10), row_default_height=dp(48))
        total_row.bind(minimum_height=total_row.setter("height"))
        self.total_volume_input = StyledInput(text="5.0", input_filter="float")
        add_row(total_row, "Итоговый объём жидкости (мл):", self.total_volume_input)
        volume_card.add_widget(total_row)

        root.add_widget(volume_card)

        # --- Карточка: соотношение VG/PG ---
        ratio_card = CardBox()
        ratio_card.add_widget(SectionLabel(text="Соотношение VG / PG", font_size="17sp"))

        ratio_grid = GridLayout(cols=2, size_hint_y=None, spacing=dp(10), row_default_height=dp(48))
        ratio_grid.bind(minimum_height=ratio_grid.setter("height"))

        self.vg_ratio_input = StyledInput(text="70", input_filter="int")
        self.pg_ratio_input = StyledInput(text="30", input_filter="int")

        add_row(ratio_grid, "VG, глицерин (%):", self.vg_ratio_input)
        add_row(ratio_grid, "PG, пропиленгликоль (%):", self.pg_ratio_input)
        ratio_card.add_widget(ratio_grid)
        root.add_widget(ratio_card)

        # --- Карточка: ароматизатор и никотин ---
        flavor_card = CardBox()
        flavor_card.add_widget(SectionLabel(text="Ароматизатор и никотин", font_size="17sp"))

        flavor_grid = GridLayout(cols=2, size_hint_y=None, spacing=dp(10), row_default_height=dp(48))
        flavor_grid.bind(minimum_height=flavor_grid.setter("height"))

        self.flavor_percent_input = StyledInput(text="10.0", input_filter="float")
        self.nic_base_input = StyledInput(text="20.0", input_filter="float")
        self.target_strength_input = StyledInput(text="3.0", input_filter="float")

        add_row(flavor_grid, "Процент ароматизатора (%):", self.flavor_percent_input)
        add_row(flavor_grid, "Крепость никобустера (мг/мл):", self.nic_base_input)
        add_row(flavor_grid, "Желаемая крепость (мг/мл):", self.target_strength_input)

        flavor_card.add_widget(flavor_grid)
        root.add_widget(flavor_card)

        # --- Кнопка расчёта ---
        calc_btn = BigButton(text="Рассчитать замес")
        calc_btn.bind(on_release=lambda *_: self.calculate())
        root.add_widget(calc_btn)

        # --- Карточка результата ---
        result_card = CardBox()
        result_card.add_widget(SectionLabel(text="Результат замеса", font_size="17sp"))

        result_grid = GridLayout(cols=2, size_hint_y=None, spacing=dp(10), row_default_height=dp(40))
        result_grid.bind(minimum_height=result_grid.setter("height"))

        self.vg_result = ResultValueLabel(text="—")
        self.pg_result = ResultValueLabel(text="—")
        self.flavor_result = ResultValueLabel(text="—")
        self.nic_result = ResultValueLabel(text="—")

        result_grid.add_widget(FieldLabel(text="VG (глицерин):"))
        result_grid.add_widget(self.vg_result)
        result_grid.add_widget(FieldLabel(text="PG (пропиленгликоль):"))
        result_grid.add_widget(self.pg_result)
        result_grid.add_widget(FieldLabel(text="Ароматизатор:"))
        result_grid.add_widget(self.flavor_result)
        result_grid.add_widget(FieldLabel(text="Никотин (никобустер):"))
        result_grid.add_widget(self.nic_result)

        result_card.add_widget(result_grid)
        root.add_widget(result_card)

        self.add_widget(root)

        # Автопересчёт и синхронизация VG/PG
        self.total_volume_input.bind(text=lambda *_: self.calculate())
        self.flavor_percent_input.bind(text=lambda *_: self.calculate())
        self.nic_base_input.bind(text=lambda *_: self.calculate())
        self.target_strength_input.bind(text=lambda *_: self.calculate())
        self.vg_ratio_input.bind(text=self._on_vg_changed)
        self.pg_ratio_input.bind(text=self._on_pg_changed)

        self.calculate()

    # --- вспомогательные обработчики ---
    def _apply_syringes_to_volume(self):
        size = safe_float(self.syringe_size_input.text)
        count = safe_float(self.syringe_count_input.text)
        self.total_volume_input.text = f"{size * count:.2f}"

    def _on_vg_changed(self, _instance, value):
        if self._syncing_ratio:
            return
        vg = int(safe_float(value, 0))
        vg = max(0, min(100, vg))
        self._syncing_ratio = True
        self.pg_ratio_input.text = str(100 - vg)
        self._syncing_ratio = False
        self.calculate()

    def _on_pg_changed(self, _instance, value):
        if self._syncing_ratio:
            return
        pg = int(safe_float(value, 0))
        pg = max(0, min(100, pg))
        self._syncing_ratio = True
        self.vg_ratio_input.text = str(100 - pg)
        self._syncing_ratio = False
        self.calculate()

    def _reset_results(self):
        self.vg_result.text = "—"
        self.pg_result.text = "—"
        self.flavor_result.text = "—"
        self.nic_result.text = "—"

    def calculate(self):
        total_volume = safe_float(self.total_volume_input.text)
        vg_pct = safe_float(self.vg_ratio_input.text)
        pg_pct = safe_float(self.pg_ratio_input.text)
        flavor_pct = safe_float(self.flavor_percent_input.text)
        nic_base = safe_float(self.nic_base_input.text)
        target_strength = safe_float(self.target_strength_input.text)
        syringe_size = safe_float(self.syringe_size_input.text, 5.0)

        if total_volume <= 0:
            self._reset_results()
            return

        if target_strength > 0:
            if nic_base <= 0:
                self._reset_results()
                show_error_popup("Ошибка расчёта", "Крепость никобустера должна быть больше 0")
                return
            nic_volume = (target_strength * total_volume) / nic_base
        else:
            nic_volume = 0.0

        flavor_volume = total_volume * (flavor_pct / 100.0)
        remaining_volume = total_volume - nic_volume - flavor_volume

        if remaining_volume < 0:
            self._reset_results()
            show_error_popup(
                "Ошибка расчёта",
                "Объём никотина и ароматизатора превышает общий объём жидкости.\n"
                "Уменьшите крепость, процент арома или увеличьте общий объём."
            )
            return

        vg_volume = remaining_volume * (vg_pct / 100.0)
        pg_volume = remaining_volume * (pg_pct / 100.0)

        self.vg_result.text = format_with_syringes(vg_volume, syringe_size)
        self.pg_result.text = format_with_syringes(pg_volume, syringe_size)
        self.flavor_result.text = format_with_syringes(flavor_volume, syringe_size)
        self.nic_result.text = format_with_syringes(nic_volume, syringe_size)


# ============================================================================
# Главный экран / приложение
# ============================================================================
class MainLayout(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", **kwargs)

        from kivy.graphics import Color, Rectangle
        with self.canvas.before:
            Color(0.06, 0.08, 0.10, 1)
            self._bg_rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update_bg, size=self._update_bg)

        tabs = TabbedPanel(do_default_tab=False, tab_pos="top_mid", tab_height=dp(50))
        tabs.background_color = (0.06, 0.08, 0.10, 1)

        ohm_item = TabbedPanelItem(text="Электрика")
        ohm_item.add_widget(OhmTab())

        mix_item = TabbedPanelItem(text="Самозамес")
        mix_item.add_widget(MixTab())

        tabs.add_widget(ohm_item)
        tabs.add_widget(mix_item)
        tabs.default_tab = ohm_item

        self.add_widget(tabs)

    def _update_bg(self, *_):
        self._bg_rect.pos = self.pos
        self._bg_rect.size = self.size


class VapeCalcApp(App):
    def build(self):
        self.title = "Калькулятор вейпера"
        try:
            self.icon = "icon.png"
        except Exception:
            pass
        return MainLayout()


if __name__ == "__main__":
    VapeCalcApp().run()
