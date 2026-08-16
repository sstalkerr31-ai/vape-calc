[app]

title = Vape Calculator
package.name = vapecalculator
package.domain = org.example

source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0

# ВНИМАНИЕ: официальная поддержка PyQt5 в python-for-android экспериментальна.
# Если сборка падает на "pyqt5" — это известное ограничение p4a/buildozer,
# а не ошибка в коде приложения. Рабочая альтернатива — переписать интерфейс
# на Kivy/KivyMD, для которых Buildozer поддерживается официально и стабильно.
requirements = python3,pyqt5

orientation = portrait
fullscreen = 0

# Иконка и заставка (опционально, положите свои файлы рядом со скриптом)
# icon.filename = %(source.dir)s/icon.png
# presplash.filename = %(source.dir)s/presplash.png

android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
