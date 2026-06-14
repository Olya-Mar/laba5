import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import os
import time
import random
import threading


# ==========================================
# ПАЛИТРА
# ==========================================
BG_MAIN      = "#060B11"
BG_SIDEBAR   = "#0B1219"
BG_CARD      = "#0F1822"
BG_INPUT     = "#131C28"
BG_BUTTON    = "#162231"
FG_CYAN      = "#1FFFFF"
FG_NEON      = "#39FF14"
FG_PINK      = "#FF3B9A"
FG_ORANGE    = "#FF8C42"
FG_RED       = "#FF4444"
FG_TEXT      = "#CDD6F4"
FG_MUTED     = "#6C7086"
FG_WHITE     = "#FFFFFF"
BORDER       = "#1E2D3D"

FONT_TITLE   = ("Consolas", 20, "bold")
FONT_H2      = ("Consolas", 12, "bold")
FONT_BODY    = ("Segoe UI", 10)
FONT_MONO    = ("Consolas", 9)
FONT_BTN     = ("Segoe UI", 10, "bold")
FONT_SMALL   = ("Segoe UI", 8)


class CyberButton(tk.Frame):
    """Кнопка с неоновой рамкой."""
    def __init__(self, parent, text, command, color=FG_CYAN, width=200, height=36):
        super().__init__(parent, bg=BG_MAIN, width=width, height=height)
        self.pack_propagate(False)
        
        self.border = tk.Frame(self, bg=color, padx=1, pady=1)
        self.border.pack(fill="both", expand=True)
        
        self.btn = tk.Button(
            self.border, text=text, command=command,
            bg=BG_BUTTON, fg=color,
            font=FONT_BTN, relief="flat", bd=0,
            activebackground=color, activeforeground=BG_MAIN,
            cursor="hand2", padx=10, pady=4
        )
        self.btn.pack(fill="both", expand=True)
        
        self.btn.bind("<Enter>", lambda e: self.btn.configure(bg=color, fg=BG_MAIN))
        self.btn.bind("<Leave>", lambda e: self.btn.configure(bg=BG_BUTTON, fg=color))
        self.bind("<Enter>", lambda e: self.btn.configure(bg=color, fg=BG_MAIN))
        self.bind("<Leave>", lambda e: self.btn.configure(bg=BG_BUTTON, fg=color))


class SortGUI:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("AVIAREYSY 2026")
        self.window.geometry("1000x700")
        self.window.configure(bg=BG_MAIN)
        self.window.minsize(900, 600)
        
        self.data_file = tk.StringVar(value=os.path.abspath("data.csv") if os.path.exists("data.csv") else "")
        self.sort_key = tk.StringVar(value="ID рейса")
        self.sort_order = tk.StringVar(value="По возрастанию")
        self.language = tk.StringVar(value="Python")
        self.running = False
        self.card_frames = {}
        self.message_queue = []
        
        self.build_ui()
        self.center_window()
    
    def center_window(self):
        self.window.update_idletasks()
        w = self.window.winfo_width()
        h = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() - w) // 2
        y = (self.window.winfo_screenheight() - h) // 2
        self.window.geometry(f"+{x}+{y}")
    
    # ==========================================
    # UI
    # ==========================================
    def build_ui(self):
        self.main_frame = tk.Frame(self.window, bg=BG_MAIN)
        self.main_frame.pack(fill="both", expand=True)
        
        self.build_sidebar()
        self.build_content()
    
    def build_sidebar(self):
        sidebar = tk.Frame(self.main_frame, bg=BG_SIDEBAR, width=230)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        
        tk.Frame(sidebar, bg=BG_SIDEBAR, height=25).pack()
        
        logo_frame = tk.Frame(sidebar, bg=BG_SIDEBAR)
        logo_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        tk.Label(logo_frame, text="ВНЕШНЯЯ", bg=BG_SIDEBAR, fg=FG_WHITE, 
                font=("Consolas", 16, "bold")).pack(anchor="w")
        tk.Label(logo_frame, text="СОРТИРОВКА", bg=BG_SIDEBAR, fg=FG_CYAN, 
                font=("Consolas", 16, "bold")).pack(anchor="w")
        
        tk.Frame(sidebar, bg=FG_CYAN, height=1).pack(fill="x", padx=20, pady=(0, 15))
        
        status_frame = tk.Frame(sidebar, bg=BG_SIDEBAR)
        status_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        self.dot = tk.Label(status_frame, text="●", bg=BG_SIDEBAR, 
                           fg=FG_MUTED, font=("Segoe UI", 10))
        self.dot.pack(side="left", padx=(0, 6))
        
        self.status_text = tk.Label(status_frame, text="Готов к работе", 
                                    bg=BG_SIDEBAR, fg=FG_MUTED, font=FONT_SMALL)
        self.status_text.pack(side="left")
        
        nav_items = [
            ("Генерация", "card_gen"),
            ("Файл и настройки", "card_file"),
            ("Запуск", "card_run"),
            ("Проверка", "card_check"),
        ]
        
        for text, card_name in nav_items:
            btn_frame = tk.Frame(sidebar, bg=BG_SIDEBAR)
            btn_frame.pack(fill="x", padx=20, pady=2)
            
            lbl = tk.Label(btn_frame, text=text, bg=BG_SIDEBAR, fg=FG_MUTED, 
                          font=("Consolas", 10), cursor="hand2", anchor="w")
            lbl.pack(fill="x", ipady=5)
            
            lbl.bind("<Enter>", lambda e, l=lbl: l.configure(fg=FG_CYAN))
            lbl.bind("<Leave>", lambda e, l=lbl: l.configure(fg=FG_MUTED))
            lbl.bind("<Button-1>", lambda e, name=card_name: self.scroll_to_card(name))
        
        tk.Frame(sidebar, bg=BORDER, height=1).pack(fill="x", padx=20, pady=(15, 10))
    
    def scroll_to_card(self, name):
        if name in self.card_frames:
            y = self.card_frames[name].winfo_y()
            total = self.content_frame.winfo_height()
            if total > 0:
                self.canvas.yview_moveto(y / total)
    
    def build_content(self):
        self.canvas = tk.Canvas(self.main_frame, bg=BG_MAIN, highlightthickness=0)
        scrollbar = tk.Scrollbar(self.main_frame, orient="vertical", command=self.canvas.yview)
        
        self.content_frame = tk.Frame(self.canvas, bg=BG_MAIN)
        
        self.content_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        def on_canvas_configure(event):
            self.canvas.itemconfig("window", width=event.width)
        
        self.canvas.bind("<Configure>", on_canvas_configure)
        self.canvas.create_window((0, 0), window=self.content_frame, anchor="nw", tags="window")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True, padx=(2, 0))
        scrollbar.pack(side="right", fill="y")
        
        def on_mousewheel(event):
            self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        self.canvas.bind("<Enter>", lambda e: self.canvas.bind_all("<MouseWheel>", on_mousewheel))
        self.canvas.bind("<Leave>", lambda e: self.canvas.unbind_all("<MouseWheel>"))
        
        top_bar = tk.Frame(self.content_frame, bg=BG_MAIN)
        top_bar.pack(fill="x", pady=(25, 15), padx=25)
        
        tk.Label(top_bar, text="ПАНЕЛЬ УПРАВЛЕНИЯ", bg=BG_MAIN, fg=FG_CYAN, 
                font=FONT_TITLE).pack(side="left")
        
        tk.Frame(self.content_frame, bg=FG_CYAN, height=1).pack(fill="x", padx=25, pady=(0, 10))
        
        cards_frame = tk.Frame(self.content_frame, bg=BG_MAIN)
        cards_frame.pack(fill="x", padx=15)
        
        # Карточка 1: Генерация
        self.card_frames["card_gen"] = tk.Frame(cards_frame, bg=BG_MAIN)
        self.card_frames["card_gen"].pack(fill="x", pady=(0, 8))
        
        c1 = self.make_card(self.card_frames["card_gen"], "ГЕНЕРАЦИЯ ТЕСТОВЫХ ДАННЫХ", FG_CYAN)
        
        c1r1 = tk.Frame(c1, bg=BG_CARD)
        c1r1.pack(fill="x", padx=20, pady=(15, 5))
        
        CyberButton(c1r1, "⚙  Создать data.csv (~1 ГБ)", 
                   self.generate_data, FG_CYAN, 250, 40).pack(side="left", padx=(0, 15))
        
        tk.Label(c1r1, text="⏱ ≈ 8 минут", bg=BG_CARD, fg=FG_MUTED, 
                font=FONT_SMALL).pack(side="left", pady=(10, 0))
        
        c1r2 = tk.Frame(c1, bg=BG_CARD)
        c1r2.pack(fill="x", padx=20, pady=(0, 15))
        tk.Label(c1r2, text="Создаёт CSV-файл с 15 млн записей авиарейсов", 
                bg=BG_CARD, fg=FG_MUTED, font=FONT_SMALL).pack(anchor="w")
        
        # Карточка 2: Файл и настройки
        self.card_frames["card_file"] = tk.Frame(cards_frame, bg=BG_MAIN)
        self.card_frames["card_file"].pack(fill="x", pady=(0, 8))
        
        c2 = self.make_card(self.card_frames["card_file"], "ВЫБОР ФАЙЛА И НАСТРОЙКИ", FG_CYAN)
        
        file_row = tk.Frame(c2, bg=BG_CARD)
        file_row.pack(fill="x", padx=20, pady=(15, 5))
        
        tk.Label(file_row, text="📂 Файл:", bg=BG_CARD, fg=FG_CYAN, 
                font=FONT_BTN).pack(side="left", padx=(0, 8))
        
        CyberButton(file_row, "ОБЗОР", self.choose_file, FG_CYAN, 80, 32).pack(side="left", padx=(0, 10))
        
        self.file_entry = tk.Entry(
            file_row, textvariable=self.data_file,
            bg=BG_INPUT, fg=FG_TEXT, font=("Consolas", 9),
            relief="flat", insertbackground=FG_CYAN, highlightthickness=0
        )
        self.file_entry.pack(side="left", fill="x", expand=True, ipady=4)
        
        opts_row = tk.Frame(c2, bg=BG_CARD)
        opts_row.pack(fill="x", padx=20, pady=(10, 15))
        
        # Ключ
        key_frame = tk.Frame(opts_row, bg=BG_CARD)
        key_frame.pack(side="left", padx=(0, 20))
        
        tk.Label(key_frame, text="🔑 Ключ:", bg=BG_CARD, fg=FG_CYAN, 
                font=FONT_BTN).pack(anchor="w", pady=(0, 4))
        
        keys = ["ID рейса", "Авиакомпания", "Номер рейса", "Город вылета",
                "Город прилёта", "Время вылета", "Длительность", "Цена билета"]
        
        km = tk.OptionMenu(key_frame, self.sort_key, *keys)
        km.config(bg=BG_INPUT, fg=FG_TEXT, font=FONT_BODY, relief="flat", 
                 highlightthickness=0, width=18, anchor="w")
        km["menu"].config(bg=BG_INPUT, fg=FG_TEXT, font=FONT_BODY,
                         activebackground=FG_CYAN, activeforeground=BG_MAIN)
        km.pack(ipadx=5, ipady=2)
        
        # Порядок
        order_frame = tk.Frame(opts_row, bg=BG_CARD)
        order_frame.pack(side="left", padx=(0, 20))
        
        tk.Label(order_frame, text="↕ Порядок:", bg=BG_CARD, fg=FG_CYAN, 
                font=FONT_BTN).pack(anchor="w", pady=(0, 4))
        
        om = tk.OptionMenu(order_frame, self.sort_order, "По возрастанию", "По убыванию")
        om.config(bg=BG_INPUT, fg=FG_TEXT, font=FONT_BODY, relief="flat",
                 highlightthickness=0, width=16, anchor="w")
        om["menu"].config(bg=BG_INPUT, fg=FG_TEXT, font=FONT_BODY,
                         activebackground=FG_CYAN, activeforeground=BG_MAIN)
        om.pack(ipadx=5, ipady=2)
        
        # Язык
        lang_frame = tk.Frame(opts_row, bg=BG_CARD)
        lang_frame.pack(side="left")
        
        tk.Label(lang_frame, text="💻 Язык:", bg=BG_CARD, fg=FG_CYAN, 
                font=FONT_BTN).pack(anchor="w", pady=(0, 4))
        
        lm = tk.OptionMenu(lang_frame, self.language, "Python", "C++")
        lm.config(bg=BG_INPUT, fg=FG_TEXT, font=FONT_BODY, relief="flat",
                 highlightthickness=0, width=12, anchor="w")
        lm["menu"].config(bg=BG_INPUT, fg=FG_TEXT, font=FONT_BODY,
                         activebackground=FG_CYAN, activeforeground=BG_MAIN)
        lm.pack(ipadx=5, ipady=2)
        
        # Карточка 3: Запуск
        self.card_frames["card_run"] = tk.Frame(cards_frame, bg=BG_MAIN)
        self.card_frames["card_run"].pack(fill="x", pady=(0, 8))
        
        c3 = self.make_card(self.card_frames["card_run"], "ЗАПУСК СОРТИРОВКИ", FG_CYAN)
        
        run_row = tk.Frame(c3, bg=BG_CARD)
        run_row.pack(fill="x", padx=20, pady=15)
        
        CyberButton(run_row, "▶  ЗАПУСТИТЬ  СОРТИРОВКУ", 
                   self.run_sort, FG_CYAN, 250, 46).pack(side="left", padx=(0, 20))
        
        self.run_status = tk.Label(run_row, text="●  Ожидание", bg=BG_CARD, 
                                  fg=FG_MUTED, font=FONT_BODY)
        self.run_status.pack(side="left")
        
        # Карточка 4: Проверка
        self.card_frames["card_check"] = tk.Frame(cards_frame, bg=BG_MAIN)
        self.card_frames["card_check"].pack(fill="x")
        
        c4 = self.make_card(self.card_frames["card_check"], "ПРОВЕРКА РЕЗУЛЬТАТА", FG_CYAN)
        
        check_row = tk.Frame(c4, bg=BG_CARD)
        check_row.pack(fill="x", padx=15, pady=12)
        
        for text, cmd, clr in [
            ("▸ Первые 10", lambda: self.show_lines("head"), FG_CYAN),
            ("▸ Последние 10", lambda: self.show_lines("tail"), FG_CYAN),
            ("▸ Случайные 10", lambda: self.show_lines("random"), FG_CYAN),
            ("✓ Проверить всё", self.check_sort, FG_NEON),
        ]:
            CyberButton(check_row, text, cmd, clr, 145, 34).pack(side="left", padx=4)
        
        # Консоль
        console_frame = tk.Frame(self.content_frame, bg=BG_MAIN)
        console_frame.pack(fill="both", expand=True, padx=15, pady=(15, 20))
        
        out_header = tk.Frame(console_frame, bg=BG_MAIN)
        out_header.pack(fill="x", padx=5, pady=(0, 4))
        
        tk.Label(out_header, text="▸  КОНСОЛЬ", bg=BG_MAIN, fg=FG_CYAN, 
                font=("Consolas", 11, "bold")).pack(side="left")
        
        clr = tk.Label(out_header, text="[очистить]", bg=BG_MAIN, fg=FG_MUTED, 
                      font=("Consolas", 8), cursor="hand2")
        clr.pack(side="right")
        clr.bind("<Button-1>", lambda e: self.clear_output())
        
        term_frame = tk.Frame(console_frame, bg=BG_INPUT)
        term_frame.pack(fill="both", expand=True)
        
        self.output = tk.Text(
            term_frame, width=70, height=999,
            bg=BG_INPUT, fg=FG_TEXT, font=FONT_MONO,
            relief="flat", insertbackground=FG_CYAN,
            highlightthickness=0, padx=12, pady=10,
            wrap=tk.WORD, state="disabled"
        )
        self.output.pack(fill="both", expand=True)
        
        self.output.tag_config("cyan", foreground=FG_CYAN)
        self.output.tag_config("green", foreground=FG_NEON)
        self.output.tag_config("red", foreground=FG_RED)
        self.output.tag_config("orange", foreground=FG_ORANGE)
        self.output.tag_config("pink", foreground=FG_PINK)
        self.output.tag_config("muted", foreground=FG_MUTED)
        self.output.tag_config("bold", font=("Consolas", 9, "bold"))
        self.output.tag_config("header", foreground=FG_CYAN, font=("Consolas", 11, "bold"))
        
        self.window.after(100, self.process_queue)
        
        self.log("")
        self.log("=" * 46, "cyan")
        self.log("  ⚡  СИСТЕМА ГОТОВА К РАБОТЕ  ⚡", "header")
        self.log("  Выберите настройки и запустите", "muted")
        self.log("  сортировку.", "muted")
        self.log("=" * 46, "cyan")
        self.log("")
    
    def make_card(self, parent, title, accent):
        card = tk.Frame(parent, bg=BG_CARD, relief="flat", bd=0,
                       highlightbackground=BORDER, highlightthickness=1)
        card.pack(fill="x")
        
        hdr = tk.Frame(card, bg=BG_CARD)
        hdr.pack(fill="x", padx=15, pady=(12, 0))
        
        tk.Label(hdr, text=title, bg=BG_CARD, fg=accent, 
                font=FONT_H2).pack(side="left")
        
        tk.Frame(card, bg=BORDER, height=1).pack(fill="x", padx=15, pady=(8, 0))
        
        return card
    
    # ==========================================
    # ЛОГИКА
    # ==========================================
    def log(self, text, tag=None):
        self.output.config(state="normal")
        if tag:
            self.output.insert(tk.END, text + "\n", tag)
        else:
            self.output.insert(tk.END, text + "\n")
        self.output.see(tk.END)
        self.output.config(state="disabled")
        self.window.update_idletasks()
    
    def process_queue(self):
        while self.message_queue:
            text, tag = self.message_queue.pop(0)
            self.output.config(state="normal")
            if tag:
                self.output.insert(tk.END, text + "\n", tag)
            else:
                self.output.insert(tk.END, text + "\n")
            self.output.see(tk.END)
            self.output.config(state="disabled")
        self.window.after(100, self.process_queue)
    
    def clear_output(self):
        self.output.config(state="normal")
        self.output.delete("1.0", tk.END)
        self.output.config(state="disabled")
    
    def set_status(self, text, color=FG_MUTED):
        self.dot.config(fg=color)
        self.status_text.config(text=text, fg=color)
        self.run_status.config(text=f"●  {text}", fg=color)
    
    def choose_file(self):
        fn = filedialog.askopenfilename(
            title="Выберите CSV файл",
            filetypes=[("CSV", "*.csv"), ("All", "*.*")]
        )
        if fn:
            self.data_file.set(fn)
    
    def reverse_sorted_file(self):
        """Переворачивает отсортированный файл (только для C++)."""
        with open("sorted.txt", "r", encoding="utf-8") as f:
            header = f.readline()
            lines = f.readlines()
        lines.reverse()
        with open("sorted.txt", "w", encoding="utf-8") as f:
            f.write(header)
            f.writelines(lines)
    
    def generate_data(self):
        if self.running:
            messagebox.showwarning("Занято", "Дождитесь завершения операции!")
            return
        
        self.running = True
        self.clear_output()
        self.message_queue.append(("", None))
        self.message_queue.append(("=" * 46, "cyan"))
        self.message_queue.append(("  ⚙  ГЕНЕРАЦИЯ ДАННЫХ", "header"))
        self.message_queue.append(("=" * 46, "cyan"))
        self.message_queue.append(("", None))
        self.set_status("Генерация...", FG_ORANGE)
        
        def run():
            try:
                proc = subprocess.Popen(
                    ["python", "-u", "generate.py"],
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
                )
                for line in iter(proc.stdout.readline, ""):
                    if line.strip():
                        s = line.rstrip()
                        if "ГОТОВО" in s or "=" in s:
                            self.message_queue.append((s, "cyan"))
                        elif "Ошибка" in s:
                            self.message_queue.append((s, "red"))
                        else:
                            self.message_queue.append((s, None))
                proc.wait()
                if proc.returncode == 0:
                    self.message_queue.append(("", None))
                    self.message_queue.append(("✔  Файл создан успешно!", "green"))
                    if not self.data_file.get():
                        self.data_file.set(os.path.abspath("data.csv"))
                    self.window.after(0, lambda: self.set_status("Готово", FG_NEON))
                else:
                    self.window.after(0, lambda: self.set_status("Ошибка", FG_RED))
            except FileNotFoundError:
                self.message_queue.append(("✘  generate.py не найден!", "red"))
                self.window.after(0, lambda: self.set_status("Ошибка", FG_RED))
            except Exception as e:
                self.message_queue.append((f"✘  {e}", "red"))
                self.window.after(0, lambda: self.set_status("Ошибка", FG_RED))
            finally:
                self.running = False
        
        threading.Thread(target=run, daemon=True).start()
    
    def run_sort(self):
        if self.running:
            messagebox.showwarning("Занято", "Дождитесь завершения операции!")
            return
        
        fp = self.data_file.get()
        if not fp or not os.path.exists(fp):
            messagebox.showerror("Ошибка", "Выберите файл!")
            return
        
        self.running = True
        key = self.sort_key.get()
        order = self.sort_order.get()
        lang = self.language.get()
        
        key_map = {
            "ID рейса": "1", "Авиакомпания": "2", "Номер рейса": "3",
            "Город вылета": "4", "Город прилёта": "5",
            "Время вылета": "6", "Длительность": "7", "Цена билета": "8"
        }
        
        self.clear_output()
        self.message_queue.append(("", None))
        self.message_queue.append(("=" * 46, "cyan"))
        self.message_queue.append((f"  ▶  {lang}  |  {key}  |  {order}", "header"))
        self.message_queue.append(("=" * 46, "cyan"))
        self.message_queue.append(("", None))
        self.set_status(f"Сортировка ({lang})...", FG_ORANGE)
        
        t0 = time.time()
        
        def run():
            try:
                if lang == "Python":
                    # Python поддерживает --reverse из коробки
                    cmd = ["python", "-u", "sort.py", key_map[key]]
                    if order == "По убыванию":
                        cmd.append("--reverse")
                    
                    proc = subprocess.Popen(
                        cmd,
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                        creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
                    )
                    
                    for line in iter(proc.stdout.readline, ""):
                        s = line.strip()
                        if not s:
                            continue
                        if "ГОТОВО" in s or "=" in s:
                            self.message_queue.append((s, "cyan"))
                        elif "Ошибка" in s:
                            self.message_queue.append((s, "red"))
                        elif "секунд" in s or "минут" in s or "Время" in s:
                            self.message_queue.append((s, "green"))
                        elif "ЭТАП" in s:
                            self.message_queue.append((s, "pink"))
                        else:
                            self.message_queue.append((s, None))
                    
                    proc.wait()
                    
                else:
                    # C++
                    if not os.path.exists("sort_cpp.exe"):
                        self.message_queue.append(("✘  sort_cpp.exe не найден!", "red"))
                        self.window.after(0, lambda: self.set_status("Ошибка", FG_RED))
                        self.running = False
                        return
                    
                    # C++ сортирует всегда по возрастанию
                    proc = subprocess.Popen(
                        ["sort_cpp.exe", key_map[key]],
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                        creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
                    )
                    
                    for line in iter(proc.stdout.readline, ""):
                        s = line.strip()
                        if not s:
                            continue
                        if "ГОТОВО" in s or "=" in s:
                            self.message_queue.append((s, "cyan"))
                        elif "Ошибка" in s:
                            self.message_queue.append((s, "red"))
                        elif "секунд" in s or "минут" in s or "Время" in s:
                            self.message_queue.append((s, "green"))
                        elif "ЭТАП" in s:
                            self.message_queue.append((s, "pink"))
                        else:
                            self.message_queue.append((s, None))
                    
                    proc.wait()
                    
                    # Для C++ переворачиваем файл если нужно
                    if order == "По убыванию":
                        self.message_queue.append(("", None))
                        self.message_queue.append(("  ↕  Переворот файла (убывание)...", "pink"))
                        self.reverse_sorted_file()
                        self.message_queue.append(("  ✔  Готово", "green"))
                
                t = time.time() - t0
                self.message_queue.append(("", None))
                self.message_queue.append((f"⏱  Общее время: {t:.1f} сек ({t/60:.1f} мин)", "cyan"))
                self.window.after(0, lambda: self.set_status("Готово", FG_NEON))
            except subprocess.TimeoutExpired:
                self.message_queue.append(("✘  Превышен лимит (10 мин)!", "red"))
                self.window.after(0, lambda: self.set_status("Таймаут", FG_RED))
            except Exception as e:
                self.message_queue.append((f"✘  {e}", "red"))
                self.window.after(0, lambda: self.set_status("Ошибка", FG_RED))
            finally:
                self.running = False
        
        threading.Thread(target=run, daemon=True).start()
    
    def show_lines(self, mode):
        if not os.path.exists("sorted.txt"):
            messagebox.showerror("Ошибка", "sorted.txt не найден!")
            return
        
        self.log("")
        self.log("-" * 46, "muted")
        
        with open("sorted.txt", "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        if mode == "head":
            self.log("▸  ПЕРВЫЕ 10 СТРОК:", "cyan")
            self.log("-" * 46, "muted")
            self.log(lines[0].strip(), "bold")
            for l in lines[1:11]:
                self.log(l.strip())
        elif mode == "tail":
            self.log("▸  ПОСЛЕДНИЕ 10 СТРОК:", "cyan")
            self.log("-" * 46, "muted")
            self.log(lines[0].strip(), "bold")
            for l in lines[-10:]:
                self.log(l.strip())
        elif mode == "random":
            self.log("▸  СЛУЧАЙНЫЕ 10 СТРОК:", "cyan")
            self.log("-" * 46, "muted")
            self.log(lines[0].strip(), "bold")
            for l in random.sample(lines[1:], min(10, len(lines)-1)):
                self.log(l.strip())
        
        self.log("-" * 46, "muted")
    
    def check_sort(self):
        if not os.path.exists("sorted.txt"):
            messagebox.showerror("Ошибка", "sorted.txt не найден!")
            return
        
        key = self.sort_key.get()
        order = self.sort_order.get()
        
        col_map = {
            "ID рейса": 0, "Авиакомпания": 1, "Номер рейса": 2,
            "Город вылета": 3, "Город прилёта": 4,
            "Время вылета": 5, "Длительность": 6, "Цена билета": 7
        }
        ci = col_map[key]
        
        self.log("")
        self.log("=" * 46, "cyan")
        self.log(f"  ✓  ПРОВЕРКА: {key} ({order})", "header")
        self.log("=" * 46, "cyan")
        self.log("")
        
        with open("sorted.txt", "r", encoding="utf-8") as f:
            f.readline()
            prev, ln, errs = None, 1, 0
            for line in f:
                ln += 1
                parts = line.strip().split(",")
                if len(parts) <= ci:
                    continue
                cur = parts[ci]
                if ci in [0, 6, 7]:
                    try:
                        cur = float(cur)
                    except:
                        pass
                
                if prev is not None:
                    if order == "По возрастанию" and cur < prev:
                        errs += 1
                        if errs <= 5:
                            self.log(f"  ✘  Строка {ln}: {prev} > {cur}", "red")
                    elif order == "По убыванию" and cur > prev:
                        errs += 1
                        if errs <= 5:
                            self.log(f"  ✘  Строка {ln}: {prev} < {cur}", "red")
                
                prev = cur
                if ln % 1000000 == 0:
                    self.log(f"  ▸  Проверено: {ln:,} строк...", "muted")
        
        self.log("")
        if errs == 0:
            self.log(f"✔  Проверка пройдена! {ln:,} строк отсортированы верно.", "green")
        else:
            self.log(f"✘  Найдено ошибок: {errs}", "red")
        self.log("-" * 46, "muted")
    
    def run(self):
        self.window.mainloop()


if __name__ == "__main__":
    SortGUI().run()