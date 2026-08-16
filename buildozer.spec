[app]

title = Vape Calculator
package.name = vapecalculator
package.domain = org.example

source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0

# Kivy — единственный UI-фреймворк с официальной стабильной поддержкой
# в python-for-android / Buildozer. Никаких экспериментальных рецептов.
requirements = python3,kivy

orientation = portrait
fullscreen = 0

# Иконка приложения (положите icon.png 512x512 рядом со скриптом —
# он уже есть в архиве android_icons.zip, который я генерировал ранее)
icon.filename = %(source.dir)s/icon.png

android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
