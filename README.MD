# Фокус-таймер / Focus Timer

## Русский

Настольное приложение для учёбы и отдыха. Фиксированное окно 540×800: всё всегда влезает и расположено по центру.

### Как запустить

- Ярлык **Focus Timer** на рабочем столе или в меню «Пуск» → «Все приложения».
- Либо через `FocusTimer.bat` в папке приложения.

Файлы приложения лежат в отдельной папке установки:

| Файл | Назначение |
| --- | --- |
| `study_timer.py` | исходный код |
| `timer.ico` | иконка |
| `FocusTimer.exe` | собранный исполняемый файл |
| `FocusTimer.bat` | запуск без консоли |

> Примечание: Windows Smart App Control блокирует запуск локально собранных неподписанных `.exe`. Поэтому рабочий вариант — ярлык **Focus Timer**, который запускает приложение через `pythonw.exe` без показа консоли.

### Возможности

- Настройка времени учёбы и отдыха в минутах
- Пресеты **25/5**, **45/10**, **50/10**
- Кнопки **Старт / Пауза**, **Сброс**, **Далее**
- Автопереключение режимов по окончании интервала (можно выключить)
- Счётчик завершённых циклов, кольцевой прогресс и звуковой сигнал
- Всплывающее уведомление внутри окна по окончании интервала

### Настройки

Кнопка **⚙** в нижней панели открывает настройки **в этом же окне**. Внизу появляются кнопки **◀ Назад**, **Применить**, **Сбросить**. Вернуться к таймеру можно также по клавише **Esc**.

Вкладки:

- **Стиль** — темы: Тёмная, Светлая, Графит
- **Цвет** — выбор цвета через палитру Windows или HEX, отдельно для учёбы и отдыха; готовые палитры: Индиго, Океан, Закат, Лес
- **Тексты** — заголовок, подзаголовок, названия режимов, статусы и подсказка

Настройки сохраняются автоматически в файле `settings.json` в папке приложения и сохраняются после перезапуска.

### Горячие клавиши

- **Enter** — сброс таймера (в режиме таймера)
- **Пробел** — старт / пауза (в режиме таймера)
- **Esc** — выход из настроек обратно в таймер

---

## English

A desktop app for focused study and breaks. Fixed 540×800 window: everything always fits and stays centered.

### How to run

- Use the **Focus Timer** shortcut on the Desktop or in Start → All apps.
- Or run `FocusTimer.bat` from the app folder.

The app files are stored in a separate installation folder:

| File | Purpose |
| --- | --- |
| `study_timer.py` | source code |
| `timer.ico` | app icon |
| `FocusTimer.exe` | compiled executable |
| `FocusTimer.bat` | console-free launcher |

> Note: Windows Smart App Control blocks locally built unsigned `.exe` files. The working option is the **Focus Timer** shortcut, which launches the app via `pythonw.exe` without showing a console.

### Features

- Set study and break durations in minutes
- Presets **25/5**, **45/10**, **50/10**
- **Start / Pause**, **Reset** and **Next** buttons
- Automatic mode switching when an interval ends (can be disabled)
- Completed-cycle counter, circular progress and sound notification
- In-app popup notification when an interval ends

### Settings

The **⚙** button in the bottom bar opens settings **in the same window**. The buttons **◀ Back**, **Apply** and **Reset** appear at the bottom. You can also return to the timer with **Esc**.

Tabs:

- **Style** — themes: Dark, Light, Graphite
- **Color** — Windows color picker or HEX input, separately for study and break; ready-made palettes: Indigo, Ocean, Sunset, Forest
- **Texts** — title, subtitle, mode names, statuses and the hint

Settings are saved automatically to `settings.json` in the app folder and persist after a restart.

### Keyboard shortcuts

- **Enter** — reset the timer (in timer view)
- **Space** — start / pause (in timer view)
- **Esc** — leave settings and return to the timer
