"""Reusable image preview window and full-screen viewer."""
from pathlib import Path
from PIL import Image, ImageOps, ImageTk
import tkinter as tk
from tkinter import ttk
from config import BG, CARD, TEXT, MUTED, ACCENT

class ImageViewer(tk.Toplevel):
    def __init__(self, master, image_paths, start_index=0):
        super().__init__(master)
        self.paths = list(image_paths)
        self.index = max(0, min(start_index, len(self.paths)-1))
        self.title("Image Viewer")
        self.configure(bg=BG)
        self.geometry("1050x760")
        self.minsize(600, 450)
        self.photo = None
        self.zoom = 1.0
        self.fullscreen = False
        self.bind("<Left>", lambda e: self.navigate(-1))
        self.bind("<Right>", lambda e: self.navigate(1))
        self.bind("<Escape>", self.exit_fullscreen)
        self.bind("<MouseWheel>", self.on_wheel)
        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", padx=16, pady=12)
        self.title_label = tk.Label(top, bg=BG, fg=TEXT, font=("Segoe UI", 12, "bold"))
        self.title_label.pack(side="left")
        tk.Button(top, text="−", command=lambda: self.change_zoom(.8), bg=CARD, fg=TEXT, relief="flat").pack(side="right", padx=3)
        tk.Button(top, text="+", command=lambda: self.change_zoom(1.25), bg=CARD, fg=TEXT, relief="flat").pack(side="right", padx=3)
        tk.Button(top, text="Fullscreen", command=self.toggle_fullscreen, bg=CARD, fg=TEXT, relief="flat").pack(side="right", padx=3)
        self.canvas = tk.Canvas(self, bg="#0B1220", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        bottom = tk.Frame(self, bg=BG)
        bottom.pack(fill="x", padx=16, pady=(0, 12))
        tk.Button(bottom, text="← Previous", command=lambda: self.navigate(-1), bg=CARD, fg=TEXT, relief="flat").pack(side="left")
        self.info = tk.Label(bottom, text="", bg=BG, fg=MUTED)
        self.info.pack(side="left", padx=14)
        tk.Button(bottom, text="Next →", command=lambda: self.navigate(1), bg=CARD, fg=TEXT, relief="flat").pack(side="right")
        self.bind("<Configure>", lambda e: self.render() if e.widget is self else None)
        self.render()

    def render(self):
        if not self.paths:
            return
        path = self.paths[self.index]
        try:
            with Image.open(path) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
                dimensions = im.size
                max_w = max(200, self.canvas.winfo_width()-30)
                max_h = max(200, self.canvas.winfo_height()-30)
                factor = min(max_w/im.width, max_h/im.height) * self.zoom
                factor = max(.05, min(factor, 5))
                im = im.resize((max(1, int(im.width*factor)), max(1, int(im.height*factor))), Image.Resampling.LANCZOS)
                self.photo = ImageTk.PhotoImage(im)
            self.canvas.delete("all")
            self.canvas.create_image(self.canvas.winfo_width()//2, self.canvas.winfo_height()//2, image=self.photo, anchor="center")
            self.title_label.config(text=path.name)
            self.info.config(text=f"{dimensions[0]} × {dimensions[1]} px     {self.index+1} / {len(self.paths)}")
        except Exception as exc:
            self.canvas.delete("all")
            self.canvas.create_text(30, 30, anchor="nw", text=f"Unable to preview image: {exc}", fill=TEXT)

    def navigate(self, delta):
        if self.paths:
            self.index = (self.index + delta) % len(self.paths)
            self.zoom = 1.0
            self.render()

    def change_zoom(self, factor):
        self.zoom = max(.15, min(5, self.zoom*factor))
        self.render()

    def on_wheel(self, event):
        self.change_zoom(1.1 if event.delta > 0 else .9)

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        self.attributes("-fullscreen", self.fullscreen)

    def exit_fullscreen(self, event=None):
        self.fullscreen = False
        self.attributes("-fullscreen", False)
