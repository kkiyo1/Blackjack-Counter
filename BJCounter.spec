# BJCounter.spec
# -*- mode: python ; coding: utf-8 -*-

import sys
import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

# 1. Собираем дата-файлы
datas = [
    ('best.pt', '.'),
]

# Автоматически подтягиваем метаданные и ресурсы для ultralytics и torch
datas += collect_data_files('ultralytics')
datas += collect_data_files('torch')

# 2. Подтягиваем скрытые импорты (особенно динамические C-расширения)
hiddenimports = [
    'PyQt6',
    'PyQt6.QtCore',
    'PyQt6.QtGui',
    'PyQt6.QtWidgets',
    'PyQt6.sip',
    'ultralytics',
    'torch',
    'torchvision',
    'cv2',
    'requests',
] + collect_submodules('ultralytics') + collect_submodules('torch')

block_cipher = None

a = Analysis(
    ['main.py'],  # Главный файл запуска
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter'],  # Исключаем лишние тяжелые модули
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='BJCounter',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # Скрывает черную консоль при запуске
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon='icon.ico' # Раскомментируй и укажи путь, если добавишь иконку
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='BJCounter',
)