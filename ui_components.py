"""Reusable styled Tkinter UI components."""
import tkinter as tk
from config import BG, SIDEBAR, CARD, CARD_ALT, TEXT, MUTED, ACCENT, HOVER, BORDER, FONT, FONT_BOLD

class NavButton(tk.Button):
    def __init__(self, master, text, command, active=False):
        super().__init__(master, text=text, command=command, anchor="w",
                         bg=HOVER if active else SIDEBAR, fg=TEXT if active else MUTED,
                         activebackground=HOVER, activeforeground=TEXT,
                         relief="flat", bd=0, padx=14, pady=9, font=FONT_BOLD,
                         cursor="hand2", highlightthickness=0)
        self.default_bg = HOVER if active else SIDEBAR
        self.bind("<Enter>", lambda e: self.configure(bg=HOVER))
        self.bind("<Leave>", lambda e: self.configure(bg=self.default_bg))

class FileCard(tk.Frame):
    def __init__(self, master, path, icon, selected, on_select, on_open, photo=None, gallery=False):
        super().__init__(master, bg=HOVER if selected else CARD, highlightthickness=1,
                         highlightbackground=ACCENT if selected else CARD, bd=0)
        self.path = path
        self.configure(cursor="hand2")
        self.preview = tk.Label(self, image=photo, text="" if photo else icon,
                                bg=HOVER if selected else CARD, fg=TEXT,
                                font=("Segoe UI Emoji", 34))
        self.preview.image = photo
        self.preview.pack(padx=8, pady=(10, 5))
        self.name_label = tk.Label(self, text=path.name, bg=HOVER if selected else CARD,
                                   fg=TEXT, font=("Segoe UI", 9), wraplength=170 if gallery else 125)
        self.name_label.pack(fill="x", padx=5, pady=(0, 9))
        for widget in (self, self.preview, self.name_label):
            widget.bind("<Button-1>", lambda e: on_select(path))
            widget.bind("<Double-Button-1>", lambda e: on_open(path))
            widget.bind("<Enter>", lambda e: self.configure(bg=HOVER))
            widget.bind("<Leave>", lambda e: self.configure(bg=HOVER if selected else CARD))

class PreviewPanel(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=SIDEBAR, width=270)
        self.pack_propagate(False)
        tk.Label(self, text="PREVIEW", bg=SIDEBAR, fg=MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=16, pady=(18, 10))
        self.image_label = tk.Label(self, bg=CARD, fg=MUTED, text="Select an item", font=FONT)
        self.image_label.pack(fill="x", padx=14, pady=5, ipady=55)
        self.image_label.image = None
        self.name = tk.Label(self, text="", bg=SIDEBAR, fg=TEXT, font=FONT_BOLD, wraplength=235)
        self.name.pack(anchor="w", padx=16, pady=(12, 6))
        self.details = tk.Label(self, text="", bg=SIDEBAR, fg=MUTED, justify="left", anchor="nw",
                                font=("Segoe UI", 9), wraplength=235)
        self.details.pack(fill="both", expand=True, padx=16, pady=4)

    def show_info(self, name, details, photo=None):
        self.name.config(text=name)
        self.details.config(text=details)
        self.image_label.config(image=photo, text="" if photo else "No preview available")
        self.image_label.image = photo
