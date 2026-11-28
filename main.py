import tkinter as tk
from tkinter import ttk, messagebox
import math
import random
import threading
import time

# Versuche winsound zu importieren (für Windows-Töne ohne externe Bibliotheken)
try:
    import winsound
    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False


class KonzentrationsTimerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Konzentrationstimer by MatoCode (v1.0)")
        self.root.geometry("540x730")
        self.root.resizable(False, False)
        self.root.configure(bg="#181825")

        # Farbpalette (Modern Dark Theme)
        self.bg_color = "#181825"
        self.card_color = "#24273a"
        self.text_color = "#cad3f5"
        self.accent_color = "#8aadf4"
        self.btn_bg = "#363a4f"
        self.btn_active = "#494d64"

        # 5 Farbstufen (alle 20% geschaffter Zeit: von Dunkelrot bis Grün)
        self.ring_colors = [
            "#8b0000",  # 0% - 20% geschafft: Dunkelrot
            "#d9381e",  # 20% - 40% geschafft: Rotorange
            "#e69d00",  # 40% - 60% geschafft: Goldgelb
            "#84cc16",  # 60% - 80% geschafft: Hellgrün / Limette
            "#16a34a",  # 80% - 100% geschafft: Sattes Grün
        ]

        # Timer-Variablen
        self.total_seconds = 25 * 60
        self.remaining_seconds = self.total_seconds
        self.is_running = False
        self.timer_job = None
        self.confetti_job = None
        self.confetti_particles = []

        # Variablen für UI-Elemente
        self.tick_enabled = tk.BooleanVar(value=False)
        self.custom_min_var = tk.StringVar(value="25")

        # Lustige Sprüche
        self.quotes = [
            "„Fokus! Dein zukünftiges Ich wird dir danken (oder zumindest nicht meckern).“",
            "„Das Handy liegt ganz weit weg. Es vermisst dich nicht, versprochen!“",
            "„Prokrastination ist wie eine Kreditkarte: Macht Spaß, bis die Rechnung kommt.“",
            "„Du schaffst das! Sogar Faultiere bewegen sich manchmal.“",
            "„Kaffee wirkt erst, wenn man dabei auch wirklich etwas tut.“",
            "„Nur noch ein bisschen durchhalten, dann darfst du wieder sinnlos ins Leere starren.“",
            "„Multitasking ist nur die Kunst, mehrere Dinge gleichzeitig zu vermasseln.“",
            "„Gehirn-Modus: AN. Katzenvideos-Modus: PAUSIERT.“",
            "„Wer arbeitet, macht Fehler. Wer nicht arbeitet, macht keine Fehler. Sei mutig!“",
            "„Atmen nicht vergessen! Sauerstoff hilft beim Denken.“",
            "„Konzentration levelt gerade hoch... Bitte nicht stören!“",
            "„Jede Minute zählt. Außer die, in denen du auf diesen Spruch starrst.“"
        ]
        self.current_quote = random.choice(self.quotes)

        self.setup_ui()
        self.draw_clock()

    def setup_ui(self):
        # --- Header Bereich ---
        header_frame = tk.Frame(self.root, bg=self.bg_color)
        header_frame.pack(fill="x", padx=20, pady=(15, 5))

        title_label = tk.Label(
            header_frame,
            text="Konzentrationstimer",
            font=("Segoe UI", 18, "bold"),
            fg=self.text_color,
            bg=self.bg_color
        )
        title_label.pack(side="left")

        subtitle_label = tk.Label(
            header_frame,
            text="by MatoCode",
            font=("Segoe UI", 10, "italic"),
            fg=self.accent_color,
            bg=self.bg_color
        )
        subtitle_label.pack(side="left", padx=(6, 0), pady=(6, 0))

        about_btn = tk.Button(
            header_frame,
            text="Über",
            font=("Segoe UI", 9, "bold"),
            bg=self.btn_bg,
            fg=self.text_color,
            activebackground=self.btn_active,
            activeforeground="white",
            relief="flat",
            padx=12,
            pady=4,
            cursor="hand2",
            command=self.show_about
        )
        about_btn.pack(side="right")

        # --- Spruch-Box ---
        quote_frame = tk.Frame(self.root, bg=self.card_color, bd=0, highlightthickness=1, highlightbackground="#363a4f")
        quote_frame.pack(fill="x", padx=20, pady=10)

        self.quote_label = tk.Label(
            quote_frame,
            text=self.current_quote,
            font=("Segoe UI", 10, "italic"),
            fg="#eed49f",
            bg=self.card_color,
            wraplength=470,
            justify="center",
            pady=10,
            padx=10
        )
        self.quote_label.pack(fill="x")

        # --- Grafische Uhr (Canvas) ---
        self.canvas_size = 290
        self.canvas = tk.Canvas(
            self.root,
            width=self.canvas_size,
            height=self.canvas_size,
            bg=self.bg_color,
            highlightthickness=0
        )
        self.canvas.pack(pady=5)

        # --- Steuerungs-Buttons (Start / Pause / Reset) ---
        ctrl_frame = tk.Frame(self.root, bg=self.bg_color)
        ctrl_frame.pack(pady=10)

        self.start_btn = tk.Button(
            ctrl_frame,
            text="▶ Start",
            font=("Segoe UI", 11, "bold"),
            bg="#16a34a",
            fg="white",
            activebackground="#15803d",
            activeforeground="white",
            relief="flat",
            width=11,
            pady=6,
            cursor="hand2",
            command=self.toggle_timer
        )
        self.start_btn.pack(side="left", padx=8)

        self.reset_btn = tk.Button(
            ctrl_frame,
            text="↺ Reset",
            font=("Segoe UI", 11, "bold"),
            bg=self.btn_bg,
            fg=self.text_color,
            activebackground=self.btn_active,
            activeforeground="white",
            relief="flat",
            width=11,
            pady=6,
            cursor="hand2",
            command=self.reset_timer
        )
        self.reset_btn.pack(side="left", padx=8)

        # --- Tick-Geräusch Checkbox ---
        sound_frame = tk.Frame(self.root, bg=self.bg_color)
        sound_frame.pack(pady=(2, 8))

        tick_check = tk.Checkbutton(
            sound_frame,
            text="Leises Tick-Geräusch aktivieren (entspannend)",
            variable=self.tick_enabled,
            font=("Segoe UI", 10),
            fg=self.text_color,
            bg=self.bg_color,
            selectcolor=self.card_color,
            activebackground=self.bg_color,
            activeforeground=self.text_color,
            cursor="hand2"
        )
        tick_check.pack()

        # --- Zeit-Vorauswahl (5 bis 60 Min) & Manuelle Eingabe ---
        preset_container = tk.Frame(self.root, bg=self.card_color, highlightthickness=1, highlightbackground="#363a4f")
        preset_container.pack(fill="x", padx=20, pady=(5, 15))

        preset_title = tk.Label(
            preset_container,
            text="Zeit wählen (Minuten):",
            font=("Segoe UI", 9, "bold"),
            fg="#a5adcb",
            bg=self.card_color
        )
        preset_title.pack(anchor="w", padx=12, pady=(8, 4))

        # Grid für die 12 Presets (2 Reihen à 6 Buttons)
        grid_frame = tk.Frame(preset_container, bg=self.card_color)
        grid_frame.pack(padx=10, pady=2)

        presets = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60]
        for idx, mins in enumerate(presets):
            row = idx // 6
            col = idx % 6
            btn = tk.Button(
                grid_frame,
                text=f"{mins}m",
                font=("Segoe UI", 9, "bold"),
                bg=self.btn_bg,
                fg=self.text_color,
                activebackground=self.accent_color,
                activeforeground="#181825",
                relief="flat",
                width=6,
                pady=4,
                cursor="hand2",
                command=lambda m=mins: self.set_time(m)
            )
            btn.grid(row=row, column=col, padx=4, pady=4)

        # Manuelle Zeit-Eingabe
        manual_frame = tk.Frame(preset_container, bg=self.card_color)
        manual_frame.pack(fill="x", padx=12, pady=(6, 10))

        tk.Label(
            manual_frame,
            text="Manuell (Minuten):",
            font=("Segoe UI", 9),
            fg=self.text_color,
            bg=self.card_color
        ).pack(side="left")

        manual_entry = tk.Entry(
            manual_frame,
            textvariable=self.custom_min_var,
            font=("Segoe UI", 10),
            width=7,
            bg="#181825",
            fg="white",
            insertbackground="white",
            relief="flat",
            justify="center"
        )
        manual_entry.pack(side="left", padx=8)
        manual_entry.bind("<Return>", lambda event: self.apply_custom_time())

        apply_btn = tk.Button(
            manual_frame,
            text="Übernehmen",
            font=("Segoe UI", 9, "bold"),
            bg=self.accent_color,
            fg="#181825",
            activebackground="#7dc4e4",
            relief="flat",
            padx=10,
            pady=2,
            cursor="hand2",
            command=self.apply_custom_time
        )
        apply_btn.pack(side="left")

    def get_current_ring_color(self):
        if self.total_seconds <= 0:
            return self.ring_colors[-1]
        progress = 1.0 - (self.remaining_seconds / self.total_seconds)
        # Index 0 bis 4 für jeweils 20% Schritte
        index = min(int(progress * 5), 4)
        return self.ring_colors[index]

    def draw_clock(self):
        # Lösche nur Uhr-Elemente, falls Konfetti aktiv ist
        self.canvas.delete("clock")

        pad = 22
        x0, y0 = pad, pad
        x1, y1 = self.canvas_size - pad, self.canvas_size - pad
        cx, cy = self.canvas_size / 2, self.canvas_size / 2

        # Äußerer dunkler Hintergrund-Ring
        self.canvas.create_oval(
            x0, y0, x1, y1,
            outline="#313244",
            width=18,
            tags="clock"
        )

        # Innerer Zifferblatt-Hintergrund
        self.canvas.create_oval(
            x0 + 12, y0 + 12, x1 - 12, y1 - 12,
            fill="#1e1e2e",
            outline="",
            tags="clock"
        )

        # Kleine Minuten-Markierungen auf dem Zifferblatt
        radius_outer = (self.canvas_size / 2) - pad - 16
        for i in range(60):
            angle = math.radians(i * 6 - 90)
            length = 8 if i % 5 == 0 else 4
            color = "#6c7086" if i % 5 == 0 else "#45475a"
            sx = cx + math.cos(angle) * radius_outer
            sy = cy + math.sin(angle) * radius_outer
            ex = cx + math.cos(angle) * (radius_outer - length)
            ey = cy + math.sin(angle) * (radius_outer - length)
            self.canvas.create_line(sx, sy, ex, ey, fill=color, width=2 if i % 5 == 0 else 1, tags="clock")

        # Fortschritts-Ring (verbleibende Zeit)
        if self.total_seconds > 0 and self.remaining_seconds > 0:
            fraction = self.remaining_seconds / self.total_seconds
            extent_angle = fraction * 359.99  # 360 genau verschwindet bei tkinter arcs manchmal
            ring_color = self.get_current_ring_color()

            self.canvas.create_arc(
                x0, y0, x1, y1,
                start=90,
                extent=extent_angle,
                style="arc",
                outline=ring_color,
                width=18,
                tags="clock"
            )

        # Zeit als Zahlen in der Mitte
        mins, secs = divmod(self.remaining_seconds, 60)
        hours, mins = divmod(mins, 60)
        if hours > 0:
            time_str = f"{hours:02d}:{mins:02d}:{secs:02d}"
            font_size = 30
        else:
            time_str = f"{mins:02d}:{secs:02d}"
            font_size = 38

        self.canvas.create_text(
            cx, cy - 8,
            text=time_str,
            font=("Segoe UI", font_size, "bold"),
            fill=self.text_color,
            tags="clock"
        )

        # Prozentanzeige darunter
        if self.total_seconds > 0:
            done_pct = int(((self.total_seconds - self.remaining_seconds) / self.total_seconds) * 100)
        else:
            done_pct = 100

        status_text = "Geschafft!" if self.remaining_seconds == 0 else f"{done_pct}% geschafft"
        self.canvas.create_text(
            cx, cy + 32,
            text=status_text,
            font=("Segoe UI", 10, "bold"),
            fill=self.get_current_ring_color() if self.remaining_seconds > 0 else "#16a34a",
            tags="clock"
        )

    def play_tick_sound(self):
        if not self.tick_enabled.get():
            return

        def _sound():
            if HAS_WINSOUND:
                # Sehr kurzer, hoher, leiser Impuls (ähnlich einer mechanischen Uhr)
                winsound.Beep(1100, 18)
            else:
                self.root.bell()

        threading.Thread(target=_sound, daemon=True).start()

    def play_finish_sound(self):
        def _sound():
            if HAS_WINSOUND:
                for freq in [523, 659, 784, 1046]:
                    winsound.Beep(freq, 130)
                    time.sleep(0.03)
            else:
                self.root.bell()

        threading.Thread(target=_sound, daemon=True).start()

    def set_time(self, minutes):
        self.stop_confetti()
        if self.is_running:
            self.is_running = False
            if self.timer_job:
                self.root.after_cancel(self.timer_job)
        self.total_seconds = minutes * 60
        self.remaining_seconds = self.total_seconds
        self.custom_min_var.set(str(minutes))
        self.start_btn.config(text="▶ Start", bg="#16a34a", activebackground="#15803d")
        self.new_quote()
        self.draw_clock()

    def apply_custom_time(self):
        val = self.custom_min_var.get().strip().replace(",", ".")
        try:
            mins = float(val)
            if mins <= 0 or mins > 600:
                messagebox.showwarning("Ungültige Zeit", "Bitte gib eine Zahl zwischen 1 und 600 Minuten ein.")
                return
            self.stop_confetti()
            if self.is_running:
                self.is_running = False
                if self.timer_job:
                    self.root.after_cancel(self.timer_job)
            self.total_seconds = int(round(mins * 60))
            self.remaining_seconds = self.total_seconds
            self.start_btn.config(text="▶ Start", bg="#16a34a", activebackground="#15803d")
            self.new_quote()
            self.draw_clock()
        except ValueError:
            messagebox.showwarning("Ungültige Eingabe", "Bitte gib eine gültige Zahl für die Minuten ein.")

    def toggle_timer(self):
        if self.remaining_seconds <= 0:
            self.reset_timer()

        if not self.is_running:
            self.stop_confetti()
            self.is_running = True
            self.start_btn.config(text="⏸ Pause", bg="#d97706", activebackground="#b45309")
            self.tick()
        else:
            self.is_running = False
            if self.timer_job:
                self.root.after_cancel(self.timer_job)
            self.start_btn.config(text="▶ Weiter", bg="#16a34a", activebackground="#15803d")

    def reset_timer(self):
        self.stop_confetti()
        self.is_running = False
        if self.timer_job:
            self.root.after_cancel(self.timer_job)
        self.remaining_seconds = self.total_seconds
        self.start_btn.config(text="▶ Start", bg="#16a34a", activebackground="#15803d")
        self.new_quote()
        self.draw_clock()

    def new_quote(self):
        choices = [q for q in self.quotes if q != self.current_quote]
        self.current_quote = random.choice(choices)
        self.quote_label.config(text=self.current_quote)

    def tick(self):
        if not self.is_running:
            return

        if self.remaining_seconds > 0:
            self.play_tick_sound()
            self.remaining_seconds -= 1

            # Alle 30 Sekunden einen neuen motivierenden/lustigen Spruch anzeigen
            if self.remaining_seconds > 0 and self.remaining_seconds % 30 == 0:
                self.new_quote()

            self.draw_clock()
            self.timer_job = self.root.after(1000, self.tick)
        else:
            self.is_running = False
            self.start_btn.config(text="▶ Start", bg="#16a34a", activebackground="#15803d")
            self.quote_label.config(text="🎉 MEGA! Zeit abgelaufen – du hast es durchgezogen! Zeit für eine Pause!")
            self.draw_clock()
            self.play_finish_sound()
            self.start_confetti()

    # --- Konfetti-Animation über das gesamte Fenster ---
    def start_confetti(self):
        self.stop_confetti()
        # Overlay-Canvas über das gesamte Hauptfenster legen
        self.confetti_overlay = tk.Canvas(
            self.root,
            width=540,
            height=730,
            bg=self.bg_color,
            highlightthickness=0
        )
        # Transparent-Effekt simulieren: Wir zeichnen Konfetti direkt als Overlay-Fenster (Toplevel)
        # Damit die komplette GUI darunter sichtbar bleibt!
        self.confetti_win = tk.Toplevel(self.root)
        self.confetti_win.overrideredirect(True)
        self.confetti_win.attributes("-topmost", True)

        # Position exakt über das Hauptfenster legen
        x = self.root.winfo_rootx()
        y = self.root.winfo_rooty()
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        self.confetti_win.geometry(f"{w}x{h}+{x}+{y}")

        # Transparenzfarbe setzen (funktioniert nativ unter Windows)
        trans_color = "#010203"
        self.confetti_win.configure(bg=trans_color)
        try:
            self.confetti_win.wm_attributes("-transparentcolor", trans_color)
        except tk.TclError:
            # Fallback für Linux/macOS falls transparentcolor nicht unterstützt wird
            self.confetti_win.attributes("-alpha", 0.85)

        self.confetti_canvas = tk.Canvas(
            self.confetti_win,
            width=w,
            height=h,
            bg=trans_color,
            highlightthickness=0
        )
        self.confetti_canvas.pack(fill="both", expand=True)

        # Klick auf Konfetti beendet die Animation sofort
        self.confetti_canvas.bind("<Button-1>", lambda e: self.stop_confetti())

        colors = ["#f38ba8", "#fab387", "#f9e2af", "#a6e3a1", "#89b4fa", "#cba6f7", "#f5c2e7", "#94e2d5"]
        self.confetti_particles = []

        for _ in range(130):
            px = random.randint(0, w)
            py = random.randint(-h, 0)
            size_w = random.randint(6, 13)
            size_h = random.randint(6, 13)
            speed_y = random.uniform(3.0, 7.5)
            drift_x = random.uniform(-1.8, 1.8)
            color = random.choice(colors)
            shape = random.choice(["rect", "oval"])

            if shape == "rect":
                item = self.confetti_canvas.create_rectangle(px, py, px + size_w, py + size_h, fill=color, outline="")
            else:
                item = self.confetti_canvas.create_oval(px, py, px + size_w, py + size_h, fill=color, outline="")

            self.confetti_particles.append({
                "id": item,
                "vx": drift_x,
                "vy": speed_y,
                "w": w,
                "h": h
            })

        self.confetti_frames = 0
        self.animate_confetti()

    def animate_confetti(self):
        if not hasattr(self, "confetti_win") or not self.confetti_win.winfo_exists():
            return

        # Hauptfenster-Position nachführen, falls es verschoben wird
        x = self.root.winfo_rootx()
        y = self.root.winfo_rooty()
        self.confetti_win.geometry(f"+{x}+{y}")

        for p in self.confetti_particles:
            self.confetti_canvas.move(p["id"], p["vx"], p["vy"])
            coords = self.confetti_canvas.coords(p["id"])
            if coords and coords[1] > p["h"]:
                # Oben wieder einfügen
                new_x = random.randint(0, p["w"])
                w_item = coords[2] - coords[0]
                h_item = coords[3] - coords[1]
                self.confetti_canvas.coords(p["id"], new_x, -15, new_x + w_item, -15 + h_item)

        self.confetti_frames += 1
        # Animation läuft ca. 7 Sekunden (210 Frames à 33ms)
        if self.confetti_frames < 210:
            self.confetti_job = self.root.after(33, self.animate_confetti)
        else:
            self.stop_confetti()

    def stop_confetti(self):
        if self.confetti_job:
            self.root.after_cancel(self.confetti_job)
            self.confetti_job = None
        if hasattr(self, "confetti_win") and self.confetti_win.winfo_exists():
            self.confetti_win.destroy()

    # --- Über-Fenster ---
    def show_about(self):
        about_win = tk.Toplevel(self.root)
        about_win.title("Über - Konzentrationstimer by MatoCode")
        about_win.geometry("450x420")
        about_win.resizable(False, False)
        about_win.configure(bg=self.bg_color)
        about_win.transient(self.root)
        about_win.grab_set()

        tk.Label(
            about_win,
            text="Konzentrationstimer by MatoCode",
            font=("Segoe UI", 14, "bold"),
            fg=self.accent_color,
            bg=self.bg_color
        ).pack(pady=(18, 2))

        tk.Label(
            about_win,
            text="Version 1.0",
            font=("Segoe UI", 10, "bold"),
            fg="#a6e3a1",
            bg=self.bg_color
        ).pack(pady=(0, 12))

        info_text = (
            "Funktionsweise:\n"
            "• Grafischer Pomodoro- und Konzentrationstimer mit analogem "
            "Fortschrittsring und digitaler Zeitanzeige.\n"
            "• Der Farbring wechselt alle 20 % geschaffter Zeit automatisch "
            "seine Farbe von Dunkelrot über Orange und Gelb bis hin zu Grün.\n"
            "• Zeitwahl über 12 Schnellwahl-Buttons (5 bis 60 Minuten) oder "
            "eine frei wählbare Minutenanzahl.\n"
            "• Optionales, dezentes Tick-Geräusch zur Förderung der Konzentration.\n"
            "• Wechselnde motivierende und humorvolle Sprüche während der Sitzung "
            "sowie eine Konfetti-Animation als Belohnung nach Ablauf der Zeit.\n\n"
            "Haftungsausschluss & Rechtliches:\n"
            "Die Nutzung dieser Software erfolgt ausdrücklich auf eigene Gefahr. "
            "Der Entwickler (MatoCode) übernimmt keinerlei Gewährleistung oder Haftung "
            "für direkte oder indirekte Schäden, Datenverluste, verpasste Termine, "
            "überkochtes Nudelwasser oder plötzliche Produktivitätsanfälle. "
            "Alle Angaben und Funktionen ohne Gewähr."
        )

        msg_frame = tk.Frame(about_win, bg=self.card_color, padx=14, pady=12)
        msg_frame.pack(fill="both", expand=True, padx=18, pady=(0, 14))

        tk.Label(
            msg_frame,
            text=info_text,
            font=("Segoe UI", 9),
            fg=self.text_color,
            bg=self.card_color,
            justify="left",
            wraplength=385
        ).pack(anchor="nw")

        close_btn = tk.Button(
            about_win,
            text="Schließen",
            font=("Segoe UI", 10, "bold"),
            bg=self.accent_color,
            fg="#181825",
            relief="flat",
            padx=20,
            pady=5,
            cursor="hand2",
            command=about_win.destroy
        )
        close_btn.pack(pady=(0, 15))


if __name__ == "__main__":
    root = tk.Tk()
    app = KonzentrationsTimerApp(root)
    root.mainloop()