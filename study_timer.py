import json
import os
import sys
import time
import tkinter as tk
from tkinter import ttk, colorchooser

try:
    import winsound
except Exception:
    winsound = None


APP_NAME = "FocusTimer"
SETTINGS_DIR = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), APP_NAME)
SETTINGS_FILE = os.path.join(SETTINGS_DIR, "settings.json")


THEMES = {
    "Тёмная": {
        "bg": "#0b1220", "card": "#121a2b", "card2": "#182235", "text": "#eef2ff",
        "muted": "#9aa7c0", "muted2": "#7f8ca6", "border": "#24324a",
        "bottom_bg": "#0e1728", "bottom_border": "#1c2a44",
        "btn": "#1b2740", "btn_hover": "#23314f", "btn_text": "#d8e3f8", "btn_text_active": "#ffffff",
        "entry_bg": "#0f1828", "entry_border": "#2a3a58",
        "preset_bg": "#1a2540", "preset_hover": "#263454", "preset_text": "#c8d6ef",
        "checkbox_text": "#d7e2f7", "checkbox_select": "#121a2b",
        "ring_track": "#1d2a42", "ring_inner": "#1a2540", "ring_inner_fill": "#101a2d",
        "hint": "#71829d", "toast_bg": "#e8eefc", "toast_text": "#111827",
    },
    "Светлая": {
        "bg": "#eef2f8", "card": "#ffffff", "card2": "#f6f8fc", "text": "#1f2937",
        "muted": "#6b7280", "muted2": "#9ca3af", "border": "#e1e6ef",
        "bottom_bg": "#ffffff", "bottom_border": "#e1e6ef",
        "btn": "#eef2f8", "btn_hover": "#e2e8f2", "btn_text": "#374151", "btn_text_active": "#111827",
        "entry_bg": "#ffffff", "entry_border": "#d6deea",
        "preset_bg": "#eef2f8", "preset_hover": "#e2e8f2", "preset_text": "#374151",
        "checkbox_text": "#374151", "checkbox_select": "#ffffff",
        "ring_track": "#e6ebf3", "ring_inner": "#dfe6f0", "ring_inner_fill": "#ffffff",
        "hint": "#9ca3af", "toast_bg": "#1f2937", "toast_text": "#ffffff",
    },
    "Графит": {
        "bg": "#16181d", "card": "#1e2128", "card2": "#262a33", "text": "#f3f4f6",
        "muted": "#a1a1aa", "muted2": "#8b8f99", "border": "#3f434d",
        "bottom_bg": "#13151a", "bottom_border": "#2b2e36",
        "btn": "#2b2f38", "btn_hover": "#363b46", "btn_text": "#d4d4d8", "btn_text_active": "#ffffff",
        "entry_bg": "#111318", "entry_border": "#454a55",
        "preset_bg": "#2b2f38", "preset_hover": "#363b46", "preset_text": "#d4d4d8",
        "checkbox_text": "#e4e4e7", "checkbox_select": "#1e2128",
        "ring_track": "#343842", "ring_inner": "#3a3e48", "ring_inner_fill": "#1a1d23",
        "hint": "#8b8f99", "toast_bg": "#f4f4f5", "toast_text": "#18181b",
    },
}

PALETTES = [
    ("Индиго", "#7c8cff", "#34d399"),
    ("Океан", "#38bdf8", "#fbbf24"),
    ("Закат", "#fb7185", "#a78bfa"),
    ("Лес", "#4ade80", "#22d3ee"),
]

DEFAULT_SETTINGS = {
    "theme": "Тёмная",
    "study_color": "#7c8cff",
    "rest_color": "#34d399",
    "title": "Фокус-таймер",
    "subtitle": "Учёба и отдых в одном ритме",
    "study_label": "Учёба",
    "rest_label": "Отдых",
    "study_status": "Сфокусируйся на задаче",
    "rest_status": "Время восстановиться",
    "ready_study": "Готов к фокусировке",
    "ready_rest": "Готов к отдыху",
    "hint": "Enter — сброс · Пробел — старт/пауза",
}

TEXT_FIELDS = [
    ("title", "Заголовок окна"),
    ("subtitle", "Подзаголовок"),
    ("study_label", "Название режима «учёба»"),
    ("rest_label", "Название режима «отдых»"),
    ("study_status", "Статус во время учёбы"),
    ("rest_status", "Статус во время отдыха"),
    ("ready_study", "Статус перед учёбой"),
    ("ready_rest", "Статус перед отдыхом"),
    ("hint", "Подсказка внизу"),
]


def resource_path(relative):
    try:
        base = sys._MEIPASS
    except Exception:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, relative)


def parse_hex(value, fallback):
    s = str(value).strip().lstrip("#")
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    if len(s) != 6:
        return fallback
    try:
        int(s, 16)
    except ValueError:
        return fallback
    return "#" + s.lower()


def mix(c1, c2, t):
    a = parse_hex(c1, "#000000")
    b = parse_hex(c2, "#ffffff")
    r = int(int(a[1:3], 16) * (1 - t) + int(b[1:3], 16) * t)
    g = int(int(a[3:5], 16) * (1 - t) + int(b[3:5], 16) * t)
    bl = int(int(a[5:7], 16) * (1 - t) + int(b[5:7], 16) * t)
    return "#%02x%02x%02x" % (r, g, bl)


def lighten(color, t):
    return mix(color, "#ffffff", t)


def contrast_text(color):
    c = parse_hex(color, "#000000")
    lum = 0.299 * int(c[1:3], 16) + 0.587 * int(c[3:5], 16) + 0.114 * int(c[5:7], 16)
    return "#0b1220" if lum > 150 else "#ffffff"


def load_settings():
    result = dict(DEFAULT_SETTINGS)
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            for key in result:
                if key in data:
                    result[key] = data[key]
    except Exception:
        pass
    result["theme"] = result["theme"] if result["theme"] in THEMES else DEFAULT_SETTINGS["theme"]
    result["study_color"] = parse_hex(result["study_color"], DEFAULT_SETTINGS["study_color"])
    result["rest_color"] = parse_hex(result["rest_color"], DEFAULT_SETTINGS["rest_color"])
    return result


def save_settings(settings):
    try:
        os.makedirs(SETTINGS_DIR, exist_ok=True)
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


class StudyTimerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Фокус-таймер")
        self.root.geometry("540x800")
        self.root.resizable(False, False)
        self.root.configure(bg="#0b1220")

        self._set_icon()

        self.s = load_settings()
        self.c = {}
        self.styled = []
        self.view = "timer"

        self.mode = "study"
        self.running = False
        self.total_seconds = 25 * 60
        self.remaining_seconds = self.total_seconds
        self.end_time = None
        self.cycles_completed = 0
        self._tick_job = None
        self.ring_size = 280

        self._compute_colors()
        self._build_ui()
        self._build_timer_view()
        self._build_settings_view()
        self._apply_texts()
        self._apply_mode_style()
        self._update_display()
        self.set_status(self.s["ready_study"])
        self.show_timer()

        self.root.bind("<Escape>", self._on_escape)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _set_icon(self):
        icon_path = resource_path("timer.ico")
        if os.path.exists(icon_path):
            try:
                self.root.iconbitmap(icon_path)
            except Exception:
                pass

    def _compute_colors(self):
        c = dict(THEMES[self.s["theme"]])
        c["study"] = self.s["study_color"]
        c["rest"] = self.s["rest_color"]
        c["soft_study"] = mix(c["card"], c["study"], 0.16)
        c["soft_rest"] = mix(c["card"], c["rest"], 0.16)
        c["study_glow"] = lighten(c["study"], 0.18)
        c["rest_glow"] = lighten(c["rest"], 0.18)
        c["primary_text_study"] = contrast_text(c["study"])
        c["primary_text_rest"] = contrast_text(c["rest"])
        self.c = c

    def _reg(self, widget, **roles):
        self.styled.append((widget, roles))

    # ---------- Bottom bar ----------

    def _build_ui(self):
        c = self.c

        self.bottom_bar = tk.Frame(self.root, bg=c["bottom_bg"], highlightthickness=1,
                                   highlightbackground=c["bottom_border"])
        self.bottom_bar.pack(side="bottom", fill="x")
        self._reg(self.bottom_bar, bg="bottom_bg", highlightbackground="bottom_border")

        # Timer controls
        self.timer_bar = tk.Frame(self.bottom_bar, bg=c["bottom_bg"])
        self._reg(self.timer_bar, bg="bottom_bg")

        self.start_pause_btn = tk.Button(self.timer_bar, text="Старт", font=("Segoe UI", 11, "bold"),
                                         bd=0, padx=14, pady=9, cursor="hand2", relief="flat",
                                         command=self.toggle_start_pause)
        self.start_pause_btn.grid(row=0, column=0, padx=(0, 8))

        self.reset_btn = self._secondary_button(self.timer_bar, "Сброс", self.reset)
        self.reset_btn.grid(row=0, column=1, padx=4)

        self.skip_btn = self._secondary_button(self.timer_bar, "Далее", self.skip)
        self.skip_btn.grid(row=0, column=2, padx=4)

        self.gear_btn = tk.Button(self.timer_bar, text="⚙", font=("Segoe UI Symbol", 13),
                                  bg=c["btn"], fg=c["btn_text"], activebackground=c["btn_hover"],
                                  activeforeground=c["btn_text_active"], bd=0, padx=10, pady=7,
                                  cursor="hand2", relief="flat", command=self.show_settings)
        self.gear_btn.grid(row=0, column=3, padx=(8, 0))
        self._reg(self.gear_btn, bg="btn", fg="btn_text",
                  activebackground="btn_hover", activeforeground="btn_text_active")

        self._bind_hover(self.reset_btn, "btn", "btn_hover")
        self._bind_hover(self.skip_btn, "btn", "btn_hover")
        self._bind_hover(self.gear_btn, "btn", "btn_hover")

        self.cycles_bottom = tk.Label(self.bottom_bar, text="Циклы: 0", font=("Segoe UI", 9),
                                      bg=c["bottom_bg"], fg=c["muted2"])
        self._reg(self.cycles_bottom, bg="bottom_bg", fg="muted2")

        # Settings controls (in the same bottom bar)
        self.settings_bar = tk.Frame(self.bottom_bar, bg=c["bottom_bg"])
        self._reg(self.settings_bar, bg="bottom_bg")

        self.back_btn = self._secondary_button(self.settings_bar, "◀ Назад", self.show_timer)
        self.back_btn.grid(row=0, column=0, padx=(0, 6))

        self.apply_btn = tk.Button(self.settings_bar, text="Применить", font=("Segoe UI", 10, "bold"),
                                   bg=c["study"], fg=c["primary_text_study"],
                                   activebackground=c["study_glow"], activeforeground=c["primary_text_study"],
                                   bd=0, padx=14, pady=8, cursor="hand2", relief="flat",
                                   command=self.apply_from_controls)
        self.apply_btn.grid(row=0, column=1, padx=6)
        self._reg(self.apply_btn, bg="study", fg="primary_text_study",
                  activebackground="study_glow", activeforeground="primary_text_study")

        self.defaults_btn = self._secondary_button(self.settings_bar, "Сбросить", self.reset_defaults)
        self.defaults_btn.grid(row=0, column=2, padx=(6, 0))

        # Main container with two views
        self.main = tk.Frame(self.root, bg=c["bg"])
        self.main.pack(side="top", fill="both", expand=True)
        self._reg(self.main, bg="bg")

        self.timer_view = tk.Frame(self.main, bg=c["bg"])
        self.settings_view = tk.Frame(self.main, bg=c["bg"])
        self._reg(self.timer_view, bg="bg")
        self._reg(self.settings_view, bg="bg")

        self.root.bind("<Return>", self._on_enter)
        self.root.bind("<space>", self._on_space)

    # ---------- Timer view ----------

    def _build_timer_view(self):
        c = self.c
        self.card = tk.Frame(self.timer_view, bg=c["card"], highlightthickness=1,
                             highlightbackground=c["border"])
        self.card.pack(fill="x")
        self._reg(self.card, bg="card", highlightbackground="border")

        self.accent_line = tk.Frame(self.card, bg=c["study"], height=3)
        self.accent_line.pack(fill="x", side="top")

        content = tk.Frame(self.card, bg=c["card"])
        content.pack(fill="x", padx=24, pady=20)
        self._reg(content, bg="card")

        self.title_label = tk.Label(content, text="", font=("Segoe UI", 23, "bold"),
                                    bg=c["card"], fg=c["text"])
        self.title_label.pack(anchor="center")
        self._reg(self.title_label, bg="card", fg="text")

        self.subtitle_label = tk.Label(content, text="", font=("Segoe UI", 10),
                                       bg=c["card"], fg=c["muted"])
        self.subtitle_label.pack(anchor="center", pady=(3, 0))
        self._reg(self.subtitle_label, bg="card", fg="muted")

        badge_wrap = tk.Frame(content, bg=c["card"])
        badge_wrap.pack(pady=(12, 10))
        self._reg(badge_wrap, bg="card")
        self.mode_badge = tk.Label(badge_wrap, text="●  Учёба", font=("Segoe UI", 11, "bold"),
                                   bg=c["soft_study"], fg=c["study"], padx=16, pady=6)
        self.mode_badge.pack()

        timer_wrap = tk.Frame(content, bg=c["card"])
        timer_wrap.pack()
        self._reg(timer_wrap, bg="card")
        self.ring_canvas = tk.Canvas(timer_wrap, width=self.ring_size, height=self.ring_size,
                                     bg=c["card"], highlightthickness=0, bd=0)
        self.ring_canvas.pack()
        self._reg(self.ring_canvas, bg="card")
        self._build_ring()

        self.status_label = tk.Label(content, text="", font=("Segoe UI", 11),
                                     bg=c["card"], fg=c["muted"])
        self.status_label.pack(pady=(6, 14))
        self._reg(self.status_label, bg="card", fg="muted")

        settings_card = tk.Frame(content, bg=c["card2"], highlightthickness=1,
                                 highlightbackground=c["border"])
        settings_card.pack(fill="x")
        self._reg(settings_card, bg="card2", highlightbackground="border")
        settings_inner = tk.Frame(settings_card, bg=c["card2"])
        settings_inner.pack(fill="x", padx=16, pady=14)
        settings_inner.columnconfigure(0, weight=1)
        settings_inner.columnconfigure(1, weight=1)
        self._reg(settings_inner, bg="card2")

        self.study_var = tk.StringVar(value="25")
        self.rest_var = tk.StringVar(value="5")
        self._build_field(settings_inner, "УЧЁБА", "мин", self.study_var, 0, "study")
        self._build_field(settings_inner, "ОТДЫХ", "мин", self.rest_var, 1, "rest")

        presets = tk.Frame(content, bg=c["card"])
        presets.pack(pady=(12, 0))
        self._reg(presets, bg="card")
        prow = tk.Frame(presets, bg=c["card"])
        prow.pack()
        self._reg(prow, bg="card")
        self.presets_label = tk.Label(prow, text="Пресеты:", font=("Segoe UI", 9),
                                      bg=c["card"], fg=c["muted2"])
        self.presets_label.pack(side="left")
        self._reg(self.presets_label, bg="card", fg="muted2")
        self._preset_button(prow, "25/5", 25, 5).pack(side="left", padx=(10, 5))
        self._preset_button(prow, "45/10", 45, 10).pack(side="left", padx=5)
        self._preset_button(prow, "50/10", 50, 10).pack(side="left", padx=5)

        options = tk.Frame(content, bg=c["card2"], highlightthickness=1,
                           highlightbackground=c["border"])
        options.pack(pady=(12, 0))
        self._reg(options, bg="card2", highlightbackground="border")
        self.auto_switch_var = tk.BooleanVar(value=True)
        self.auto_cb = tk.Checkbutton(
            options, text="Автопереключение режимов", variable=self.auto_switch_var,
            font=("Segoe UI", 10), anchor="center", padx=12, pady=9,
            bd=0, highlightthickness=0)
        self.auto_cb.pack()
        self._reg(self.auto_cb, bg="card2", fg="checkbox_text",
                  activebackground="card2", activeforeground="btn_text_active",
                  selectcolor="checkbox_select")

        self.hint_label = tk.Label(content, text="", font=("Segoe UI", 9),
                                   bg=c["card"], fg=c["hint"])
        self.hint_label.pack(pady=(12, 0))
        self._reg(self.hint_label, bg="card", fg="hint")

    def _secondary_button(self, parent, text, command):
        c = self.c
        btn = tk.Button(parent, text=text, font=("Segoe UI", 10),
                        bg=c["btn"], fg=c["btn_text"], activebackground=c["btn_hover"],
                        activeforeground=c["btn_text_active"], bd=0, padx=10, pady=9,
                        cursor="hand2", relief="flat", command=command)
        self._reg(btn, bg="btn", fg="btn_text",
                  activebackground="btn_hover", activeforeground="btn_text_active")
        return btn

    def _bind_hover(self, widget, normal_key, hover_key):
        widget.bind("<Enter>", lambda e, w=widget, k=hover_key: w.config(bg=self.c.get(k, k)))
        widget.bind("<Leave>", lambda e, w=widget, k=normal_key: w.config(bg=self.c.get(k, k)))

    def _preset_button(self, parent, text, study, rest):
        c = self.c
        btn = tk.Button(parent, text=text, font=("Segoe UI", 9),
                        bg=c["preset_bg"], fg=c["preset_text"], activebackground=c["preset_hover"],
                        activeforeground=c["btn_text_active"], bd=0, padx=9, pady=4,
                        cursor="hand2", relief="flat",
                        command=lambda s=study, r=rest: self.apply_preset(s, r))
        self._reg(btn, bg="preset_bg", fg="preset_text",
                  activebackground="preset_hover", activeforeground="btn_text_active")
        self._bind_hover(btn, "preset_bg", "preset_hover")
        return btn

    def _build_field(self, parent, label, unit, var, col, kind):
        c = self.c
        wrap = tk.Frame(parent, bg=c["card2"])
        wrap.grid(row=0, column=col, sticky="ew", padx=(0 if col == 0 else 8, 8 if col == 0 else 0))
        self._reg(wrap, bg="card2")

        accent = "study" if kind == "study" else "rest"
        lbl = tk.Label(wrap, text=label, font=("Segoe UI", 9, "bold"),
                       bg=c["card2"], fg=c[accent])
        lbl.pack(anchor="center", pady=(0, 5))
        self._reg(lbl, bg="card2", fg=accent)

        row = tk.Frame(wrap, bg=c["card2"])
        row.pack()
        self._reg(row, bg="card2")

        vcmd = (self.root.register(self._validate_minutes_input), "%P")
        entry = tk.Entry(row, textvariable=var, font=("Segoe UI", 15), width=5, justify="center",
                         relief="flat", bd=0, bg=c["entry_bg"], fg=c["text"],
                         insertbackground=c["text"], validate="key", validatecommand=vcmd,
                         highlightthickness=1, highlightbackground=c["entry_border"],
                         highlightcolor=c[accent])
        entry.pack(side="left", ipady=5)
        self._reg(entry, bg="entry_bg", fg="text", insertbackground="text",
                  highlightbackground="entry_border", highlightcolor=accent)

        ul = tk.Label(row, text=unit, font=("Segoe UI", 9), bg=c["card2"], fg=c["muted"])
        ul.pack(side="left", padx=(7, 0))
        self._reg(ul, bg="card2", fg="muted")

        if kind == "study":
            self.study_entry = entry
        else:
            self.rest_entry = entry

    def _build_ring(self):
        c = self.c
        self.ring_canvas.delete("all")
        s = self.ring_size
        pad = 18
        self.ring_bbox = (pad, pad, s - pad, s - pad)

        self.ring_canvas.create_oval(*self.ring_bbox, outline=c["ring_track"], width=13)
        self.ring_fg = self.ring_canvas.create_arc(*self.ring_bbox, start=90, extent=0,
                                                   style="arc", outline=c["study"], width=13)

        inner = 34
        self.ring_canvas.create_oval(inner, inner, s - inner, s - inner,
                                     outline=c["ring_inner"], width=1, fill=c["ring_inner_fill"])

        font_size = max(26, int(s * 0.17))
        self.time_text = self.ring_canvas.create_text(s / 2, s / 2 - 8, text="25:00",
                                                      font=("Segoe UI", font_size, "bold"),
                                                      fill=c["text"])
        self.mode_text = self.ring_canvas.create_text(s / 2, s / 2 + max(28, int(s * 0.13)),
                                                      text="УЧЁБА", font=("Segoe UI", 10, "bold"),
                                                      fill=c["muted"])

    def _update_ring(self):
        c = self.c
        ratio = 0.0 if self.total_seconds <= 0 else (self.total_seconds - self.remaining_seconds) / self.total_seconds
        ratio = max(0.0, min(1.0, ratio))
        color = c["study"] if self.mode == "study" else c["rest"]
        label = self.s["study_label"] if self.mode == "study" else self.s["rest_label"]

        self.ring_canvas.itemconfig(self.ring_fg, extent=-360 * ratio, outline=color)
        self.ring_canvas.itemconfig(self.time_text, text=self.format_time(self.remaining_seconds))
        self.ring_canvas.itemconfig(self.mode_text, text=label.upper(), fill=color)

    # ---------- Settings view (same window) ----------

    def _build_settings_view(self):
        c = self.c
        self._style_notebook()

        self.notebook = ttk.Notebook(self.settings_view)
        self.notebook.pack(fill="both", expand=True, padx=18, pady=16)

        # Style tab
        tab_style = tk.Frame(self.notebook, bg=c["card"])
        self.notebook.add(tab_style, text="Стиль")
        tk.Label(tab_style, text="Тема оформления", font=("Segoe UI", 12, "bold"),
                 bg=c["card"], fg=c["text"]).pack(anchor="w", padx=18, pady=(20, 10))
        self._reg(tab_style, bg="card")

        self.theme_var = tk.StringVar(value=self.s["theme"])
        for theme in THEMES:
            rb = tk.Radiobutton(tab_style, text=theme, variable=self.theme_var, value=theme,
                                font=("Segoe UI", 11), bg=c["card"], fg=c["text"],
                                activebackground=c["card"], activeforeground=c["text"],
                                selectcolor=c["card2"], anchor="w", padx=18,
                                bd=0, highlightthickness=0)
            rb.pack(fill="x", pady=2)
            self._reg(rb, bg="card", fg="text", activebackground="card",
                      activeforeground="text", selectcolor="card2")

        note = tk.Label(tab_style, text="Нажмите «Применить», чтобы увидеть изменения.\n"
                                       "Настройки сохраняются автоматически.",
                        font=("Segoe UI", 9), bg=c["card"], fg=c["muted"], justify="left")
        note.pack(anchor="w", padx=18, pady=18)
        self._reg(note, bg="card", fg="muted")

        # Color tab
        tab_color = tk.Frame(self.notebook, bg=c["card"])
        self.notebook.add(tab_color, text="Цвет")
        self._reg(tab_color, bg="card")
        self.color_vars = {}

        def pick_color(var, key, swatch):
            rgb, hexv = colorchooser.askcolor(color=parse_hex(var.get(), self.s[key]), title="Выберите цвет")
            if hexv:
                var.set(hexv.lower())
                swatch.config(bg=hexv, activebackground=hexv)

        def color_row(parent, key, title, top):
            frame = tk.Frame(parent, bg=c["card"])
            frame.pack(fill="x", padx=18, pady=(top, 0))
            self._reg(frame, bg="card")
            lbl = tk.Label(frame, text=title, font=("Segoe UI", 10, "bold"),
                           bg=c["card"], fg=c["text"])
            lbl.pack(anchor="w")
            self._reg(lbl, bg="card", fg="text")
            row = tk.Frame(frame, bg=c["card"])
            row.pack(fill="x", pady=(6, 0))
            self._reg(row, bg="card")

            var = tk.StringVar(value=self.s[key])
            swatch = tk.Button(row, text="   ", bg=var.get(), activebackground=var.get(),
                               bd=0, relief="flat", cursor="hand2", width=4,
                               command=lambda v=var, k=key: pick_color(v, k, swatch))
            swatch.pack(side="left")

            def on_entry(_e=None):
                parsed = parse_hex(var.get(), self.s[key])
                swatch.config(bg=parsed, activebackground=parsed)

            accent = "study" if key == "study_color" else "rest"
            ent = tk.Entry(row, textvariable=var, font=("Segoe UI", 11), width=10,
                           bg=c["entry_bg"], fg=c["text"], insertbackground=c["text"],
                           relief="flat", bd=0, highlightthickness=1,
                           highlightbackground=c["entry_border"], highlightcolor=c[accent])
            ent.pack(side="left", padx=(8, 0), ipady=4)
            ent.bind("<KeyRelease>", on_entry)
            self._reg(ent, bg="entry_bg", fg="text", insertbackground="text",
                      highlightbackground="entry_border", highlightcolor=accent)
            self.color_vars[key] = var
            return swatch

        self.swatch_study = color_row(tab_color, "study_color", "Цвет учёбы", 20)
        self.swatch_rest = color_row(tab_color, "rest_color", "Цвет отдыха", 16)

        plabel = tk.Label(tab_color, text="Готовые палитры", font=("Segoe UI", 10, "bold"),
                          bg=c["card"], fg=c["text"])
        plabel.pack(anchor="w", padx=18, pady=(22, 6))
        self._reg(plabel, bg="card", fg="text")
        pal_frame = tk.Frame(tab_color, bg=c["card"])
        pal_frame.pack(anchor="w", padx=18)
        self._reg(pal_frame, bg="card")
        for name, s_col, r_col in PALETTES:
            def use_palette(s=s_col, r=r_col):
                self.color_vars["study_color"].set(s)
                self.color_vars["rest_color"].set(r)
                self.swatch_study.config(bg=s, activebackground=s)
                self.swatch_rest.config(bg=r, activebackground=r)
            b = tk.Button(pal_frame, text=name, font=("Segoe UI", 9),
                          bg=c["preset_bg"], fg=c["preset_text"], activebackground=c["preset_hover"],
                          activeforeground=c["btn_text_active"], bd=0, padx=10, pady=5,
                          cursor="hand2", relief="flat", command=use_palette)
            b.pack(side="left", padx=(0, 6))
            self._reg(b, bg="preset_bg", fg="preset_text",
                      activebackground="preset_hover", activeforeground="btn_text_active")
            self._bind_hover(b, "preset_bg", "preset_hover")

        # Text tab
        tab_text = tk.Frame(self.notebook, bg=c["card"])
        self.notebook.add(tab_text, text="Тексты")
        self._reg(tab_text, bg="card")
        self.text_canvas = tk.Canvas(tab_text, bg=c["card"], highlightthickness=0, bd=0)
        self.text_canvas.pack(side="left", fill="both", expand=True)
        self._reg(self.text_canvas, bg="card")
        self.text_scroll = ttk.Scrollbar(tab_text, orient="vertical", command=self.text_canvas.yview)
        self.text_scroll.pack(side="right", fill="y")
        self.text_form = tk.Frame(self.text_canvas, bg=c["card"])
        self.text_form.bind("<Configure>", self._on_text_form_configure)
        self.text_canvas.create_window((0, 0), window=self.text_form, anchor="nw")
        self.text_canvas.configure(yscrollcommand=self.text_scroll.set)
        self._reg(self.text_form, bg="card")
        self.text_canvas.bind_all("<MouseWheel>", self._on_settings_mousewheel)

        self.text_vars = {}
        for i, (key, label) in enumerate(TEXT_FIELDS):
            lbl = tk.Label(self.text_form, text=label, font=("Segoe UI", 9, "bold"),
                           bg=c["card"], fg=c["muted"])
            lbl.pack(anchor="w", padx=18, pady=(14 if i == 0 else 9, 0))
            self._reg(lbl, bg="card", fg="muted")
            var = tk.StringVar(value=self.s[key])
            ent = tk.Entry(self.text_form, textvariable=var, font=("Segoe UI", 11),
                           bg=c["entry_bg"], fg=c["text"], insertbackground=c["text"],
                           relief="flat", bd=0, highlightthickness=1,
                           highlightbackground=c["entry_border"], highlightcolor=c["study"])
            ent.pack(fill="x", padx=18, ipady=5)
            self._reg(ent, bg="entry_bg", fg="text", insertbackground="text",
                      highlightbackground="entry_border", highlightcolor="study")
            self.text_vars[key] = var

    def _style_notebook(self):
        c = self.c
        style = ttk.Style()
        style.configure("TNotebook", background=c["card"], borderwidth=0)
        style.configure("TNotebook.Tab", background=c["card2"], foreground=c["text"],
                        padding=(10, 6), font=("Segoe UI", 10))
        style.map("TNotebook.Tab", background=[("selected", c["card"])])

    def _on_text_form_configure(self, _event=None):
        self.text_canvas.configure(scrollregion=self.text_canvas.bbox("all"))

    def _on_settings_mousewheel(self, event):
        if self.view == "settings":
            self.text_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _refresh_settings_controls(self):
        self.theme_var.set(self.s["theme"])
        for key, var in self.color_vars.items():
            var.set(self.s[key])
        for key, var in self.text_vars.items():
            var.set(self.s[key])
        self.swatch_study.config(bg=self.s["study_color"], activebackground=self.s["study_color"])
        self.swatch_rest.config(bg=self.s["rest_color"], activebackground=self.s["rest_color"])
        self.text_canvas.yview_moveto(0)

    def show_settings(self):
        self.timer_view.pack_forget()
        self.timer_bar.pack_forget()
        self.cycles_bottom.pack_forget()
        self._refresh_settings_controls()
        self.settings_view.pack(fill="both", expand=True, padx=18, pady=(14, 0))
        self.settings_bar.pack(pady=10)
        self.view = "settings"
        self.root.title("Настройки")

    def show_timer(self):
        self.settings_view.pack_forget()
        self.settings_bar.pack_forget()
        self.timer_view.pack(fill="both", expand=True, padx=18, pady=14)
        self.timer_bar.pack(pady=10)
        self.cycles_bottom.pack(pady=(0, 6))
        self.view = "timer"
        self._apply_mode_style()

    def _on_escape(self, _event=None):
        if self.view == "settings":
            self.show_timer()

    def _on_enter(self, _event=None):
        if self.view == "timer" and not self.running:
            self.reset()

    def _on_space(self, _event=None):
        if self.view != "timer":
            return
        if isinstance(self.root.focus_get(), tk.Entry):
            return
        self.toggle_start_pause()
        return "break"

    def _validate_minutes_input(self, proposed):
        return proposed == "" or (proposed.isdigit() and len(proposed) <= 3)

    def clamp_minutes(self, value, min_v, max_v, fallback):
        try:
            n = int(value)
        except Exception:
            return fallback
        return max(min_v, min(max_v, n))

    def get_mode_minutes(self, mode):
        if mode == "study":
            val = self.clamp_minutes(self.study_var.get(), 1, 300, 25)
            self.study_var.set(str(val))
            return val
        val = self.clamp_minutes(self.rest_var.get(), 1, 120, 5)
        self.rest_var.set(str(val))
        return val

    def format_time(self, seconds):
        s = max(0, int(seconds))
        return f"{s // 60:02d}:{s % 60:02d}"

    def _apply_texts(self):
        self.title_label.config(text=self.s["title"])
        self.subtitle_label.config(text=self.s["subtitle"])
        self.hint_label.config(text=self.s["hint"])

    def _apply_mode_style(self):
        c = self.c
        is_study = self.mode == "study"
        color = c["study"] if is_study else c["rest"]
        soft = c["soft_study"] if is_study else c["soft_rest"]
        glow = c["study_glow"] if is_study else c["rest_glow"]
        primary = c["primary_text_study"] if is_study else c["primary_text_rest"]
        name = self.s["study_label"] if is_study else self.s["rest_label"]

        self.accent_line.config(bg=color)
        self.mode_badge.config(text=f"●  {name}", bg=soft, fg=color)
        self.start_pause_btn.config(bg=color, fg=primary, activebackground=glow, activeforeground=primary)
        self._update_ring()
        if self.view == "timer":
            self.root.title(f"{self.format_time(self.remaining_seconds)} — {name}")

    def _update_display(self):
        self._apply_mode_style()
        self.cycles_bottom.config(text=f"Циклы: {self.cycles_completed}")

    def set_status(self, text):
        self.status_label.config(text=text)

    def _status_for_mode(self, active=True):
        if active:
            return self.s["study_status"] if self.mode == "study" else self.s["rest_status"]
        return self.s["ready_study"] if self.mode == "study" else self.s["ready_rest"]

    def _sync_inputs(self):
        self.get_mode_minutes("study")
        self.get_mode_minutes("rest")

    def apply_preset(self, study, rest):
        self.study_var.set(str(study))
        self.rest_var.set(str(rest))
        if not self.running:
            self.reset()
            self.set_status("Пресет применён")
        else:
            self._sync_inputs()
            self.set_status("Пресет сохранён для следующего интервала")

    def toggle_start_pause(self):
        self.pause() if self.running else self.start()

    def start(self):
        if self.running:
            return
        if self.start_pause_btn.cget("text") == "Старт" or self.remaining_seconds <= 0:
            self._sync_inputs()
            self.total_seconds = self.get_mode_minutes(self.mode) * 60
            self.remaining_seconds = self.total_seconds

        self.running = True
        self.end_time = time.monotonic() + self.remaining_seconds
        self.start_pause_btn.config(text="Пауза")
        self.set_status(self._status_for_mode(True))
        self._schedule_tick()
        self._update_display()

    def pause(self):
        if not self.running:
            return
        if self.end_time is not None:
            self.remaining_seconds = max(0, int(round(self.end_time - time.monotonic())))
        self.running = False
        self.end_time = None
        self._cancel_tick()
        self.start_pause_btn.config(text="Продолжить")
        self.set_status("Пауза")
        self._update_display()

    def reset(self):
        self.running = False
        self.end_time = None
        self._cancel_tick()
        self._sync_inputs()
        self.total_seconds = self.get_mode_minutes(self.mode) * 60
        self.remaining_seconds = self.total_seconds
        self.start_pause_btn.config(text="Старт")
        self.set_status(self._status_for_mode(False))
        self._update_display()

    def skip(self):
        self.running = False
        self.end_time = None
        self._cancel_tick()
        self.mode = "rest" if self.mode == "study" else "study"
        self._sync_inputs()
        self.total_seconds = self.get_mode_minutes(self.mode) * 60
        self.remaining_seconds = self.total_seconds
        self.start_pause_btn.config(text="Старт")
        name = self.s["study_label"] if self.mode == "study" else self.s["rest_label"]
        self.set_status(f"Переключено: {name.lower()}")
        self._update_display()

    def _cancel_tick(self):
        if self._tick_job is not None:
            try:
                self.root.after_cancel(self._tick_job)
            except Exception:
                pass
            self._tick_job = None

    def _schedule_tick(self):
        self._cancel_tick()
        self._tick_job = self.root.after(200, self._tick)

    def _tick(self):
        if not self.running or self.end_time is None:
            return
        remaining = int(round(self.end_time - time.monotonic()))
        if remaining <= 0:
            self.remaining_seconds = 0
            self._update_display()
            self._finish_interval()
            return
        if remaining != self.remaining_seconds:
            self.remaining_seconds = remaining
            self._update_display()
        self._schedule_tick()

    def _play_sound(self):
        if winsound is not None:
            try:
                for freq, dur in [(523, 140), (659, 140), (784, 140), (1047, 260)]:
                    winsound.Beep(freq, dur)
                return
            except Exception:
                pass
        try:
            print("\a", end="", flush=True)
        except Exception:
            pass

    def _finish_interval(self):
        self._cancel_tick()
        self.running = False
        self.end_time = None
        finished_mode = self.mode

        if finished_mode == "study":
            self.cycles_completed += 1

        self._update_display()
        self.root.bell()
        self.root.after(50, self._play_sound)

        self.mode = "rest" if finished_mode == "study" else "study"
        self._sync_inputs()
        self.total_seconds = self.get_mode_minutes(self.mode) * 60
        self.remaining_seconds = self.total_seconds
        self._update_display()

        if self.auto_switch_var.get():
            self.running = True
            self.end_time = time.monotonic() + self.remaining_seconds
            self.start_pause_btn.config(text="Пауза")
            self.set_status(self._status_for_mode(True))
            self._schedule_tick()
            self._update_display()
            a = self.s["study_label"] if finished_mode == "study" else self.s["rest_label"]
            b = self.s["rest_label"] if finished_mode == "study" else self.s["study_label"]
            msg = f"{a} завершена — началась {b.lower()}"
        else:
            self.start_pause_btn.config(text="Старт")
            self.set_status(self._status_for_mode(False))
            a = self.s["study_label"] if finished_mode == "study" else self.s["rest_label"]
            b = self.s["rest_label"] if finished_mode == "study" else self.s["study_label"]
            msg = f"{a} завершена. Нажми «Старт» для {b.lower()}"

        self._toast(msg)

    def _toast(self, message):
        toast = tk.Label(self.root, text=message, font=("Segoe UI", 10, "bold"),
                         bg=self.c["toast_bg"], fg=self.c["toast_text"], padx=14, pady=8)
        toast.place(relx=0.5, rely=0.945, anchor="s")
        self.root.after(2600, toast.destroy)
        try:
            self.root.deiconify()
            self.root.lift()
            self.root.attributes("-topmost", True)
            self.root.after(250, lambda: self.root.attributes("-topmost", False))
        except Exception:
            pass

    # ---------- Applying settings ----------

    def apply_theme_settings(self, new_settings, save=True):
        for key in DEFAULT_SETTINGS:
            if key in new_settings:
                value = new_settings[key]
                if isinstance(value, str):
                    value = value.strip() or DEFAULT_SETTINGS[key]
                self.s[key] = value
        self.s["theme"] = self.s["theme"] if self.s["theme"] in THEMES else DEFAULT_SETTINGS["theme"]
        self.s["study_color"] = parse_hex(self.s["study_color"], DEFAULT_SETTINGS["study_color"])
        self.s["rest_color"] = parse_hex(self.s["rest_color"], DEFAULT_SETTINGS["rest_color"])

        self._compute_colors()
        for widget, roles in self.styled:
            cfg = {opt: self.c.get(key, key) for opt, key in roles.items()}
            try:
                widget.config(**cfg)
            except Exception:
                pass

        self._style_notebook()
        self.swatch_study.config(bg=self.s["study_color"], activebackground=self.s["study_color"])
        self.swatch_rest.config(bg=self.s["rest_color"], activebackground=self.s["rest_color"])

        self._build_ring()
        self._apply_texts()
        self._apply_mode_style()
        was_paused = (not self.running and self.start_pause_btn.cget("text") == "Продолжить")
        self.start_pause_btn.config(text="Пауза" if self.running else
                                    ("Продолжить" if self.remaining_seconds < self.total_seconds else "Старт"))
        self.set_status("Пауза" if was_paused else self._status_for_mode(self.running))
        self._update_display()
        if save:
            save_settings(self.s)

    def collect_settings(self):
        return {
            "theme": self.theme_var.get(),
            "study_color": self.color_vars["study_color"].get(),
            "rest_color": self.color_vars["rest_color"].get(),
            **{k: v.get() for k, v in self.text_vars.items()},
        }

    def apply_from_controls(self):
        self.apply_theme_settings(self.collect_settings())

    def reset_defaults(self):
        self.s = dict(DEFAULT_SETTINGS)
        self.apply_theme_settings(self.s)
        self._refresh_settings_controls()

    def on_close(self):
        self._cancel_tick()
        self.root.destroy()


def main():
    root = tk.Tk()
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            from ctypes import windll
            windll.user32.SetProcessDPIAware()
        except Exception:
            pass

    StudyTimerApp(root)

    root.update_idletasks()
    w = root.winfo_width()
    h = root.winfo_height()
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    x = max(0, (sw - w) // 2)
    y = max(0, (sh - h) // 4)
    root.geometry(f"{w}x{h}+{x}+{y}")

    root.mainloop()


if __name__ == "__main__":
    main()
