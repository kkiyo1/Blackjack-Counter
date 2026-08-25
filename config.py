TRANSLATIONS = {
    'RU': {
        'title_main': "Blackjack Hi-Lo Counter — Настройки",
        'game_group': "Параметры стола",
        'decks_label': "Колоды в шузе:",
        'view_group': "Режимы работы",
        'chk_bboxes': "Показывать рамки карт",
        'chk_hotkeys': "Включить горячие клавиши (F1 - Сброс)",
        'roi_group': "Область захвата",
        'btn_select_roi': "Выбрать область стола на экране",
        'roi_status_default': "Чтобы разблокировать оверлей выберите область экрана",
        'btn_start_show': "ПОКАЗАТЬ ОВЕРЛЕЙ",
        'btn_start_hide': "СКРЫТЬ ОВЕРЛЕЙ",
        'overlay_title': "BJ COUNTER",
        'true_count': "True Count:"
    },
    'ENG': {
        'title_main': "Blackjack Hi-Lo Counter — Settings",
        'game_group': "Table Settings",
        'decks_label': "Decks in shoe:",
        'view_group': "Modes",
        'chk_bboxes': "Show card bounding boxes",
        'chk_hotkeys': "Enable hotkeys (F1 - Reset)",
        'roi_group': "Capture Area",
        'btn_select_roi': "Select table area on screen",
        'roi_status_default': "To unlock overlay select an area of ​​the screen.",
        'btn_start_show': "SHOW OVERLAY",
        'btn_start_hide': "HIDE OVERLAY",
        'overlay_title': "BJ COUNTER",
        'true_count': "True Count:"
    }
}

# Значения карт для алгоритма Hi-Lo
HILO_VALUES = {
    '2': 1, '3': 1, '4': 1, '5': 1, '6': 1,
    '7': 0, '8': 0, '9': 0,
    '10': -1, 'J': -1, 'Q': -1, 'K': -1, 'A': -1,
    'cuttingcard': 0
}