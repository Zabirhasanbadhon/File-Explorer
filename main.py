"""ZaBir File Explorer - modern Tkinter + Pillow file manager."""
from pathlib import Path
import os
import threading
import queue
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

from PIL import Image, ImageTk, ImageOps
from config import *
from file_manager import FileManager
from thumbnail_manager import ThumbnailManager
from image_viewer import ImageViewer
from ui_components import NavButton, FileCard, PreviewPanel
from utils import format_size, modified_string, file_type, item_icon, is_image, safe_stat

class ZaBirFileExplorer:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry(WINDOW_SIZE)
        self.root.minsize(MIN_WIDTH, MIN_HEIGHT)
        self.root.configure(bg=BG)
        self.fm = FileManager()
        self.thumbs = ThumbnailManager()
        self.ui_queue = queue.Queue()
        self.current_dir = Path.home()
        self.history = [self.current_dir]
        self.history_index = 0
        self.items = []
        self.visible_items = []
        self.selected = set()
        self.photos = []
        self.view_mode = "grid"
        self.sort_mode = "name"
        self.show_hidden = False
        self.recursive_search = False
        self.preview_visible = True
        self.gallery_mode = False
        self.favorites = []
        self.recent = []
        self.search_after = None
        self.scan_token = 0
        self._build_style()
        self._build_ui()
        self._bind_shortcuts()
        self.navigate(self.current_dir, add_history=False)
        self.root.after(80, self._process_queue)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _build_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", background=CARD, fieldbackground=CARD, foreground=TEXT,
                        rowheight=34, borderwidth=0, font=FONT)
        style.configure("Treeview.Heading", background=CARD_ALT, foreground=TEXT,
                        relief="flat", font=FONT_BOLD)
        style.map("Treeview", background=[("selected", "#315783")], foreground=[("selected", TEXT)])
        style.configure("Vertical.TScrollbar", background=CARD_ALT, troughcolor=BG, bordercolor=BG, arrowcolor=TEXT)

    def _build_ui(self):
        # Top application bar
        top = tk.Frame(self.root, bg=BG, height=62)
        top.pack(fill="x", padx=18, pady=(12, 8))
        top.pack_propagate(False)
        tk.Label(top, text="◈", bg=BG, fg=ACCENT, font=("Segoe UI", 23, "bold")).pack(side="left", padx=(2, 8))
        tk.Label(top, text="ZaBir File Explorer", bg=BG, fg=TEXT, font=("Segoe UI", 14, "bold")).pack(side="left")
        tk.Button(top, text="⚙", command=self.settings_menu, bg=BG, fg=MUTED, relief="flat",
                  font=("Segoe UI", 16), cursor="hand2").pack(side="right", padx=5)
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(top, textvariable=self.search_var, bg=CARD, fg=TEXT,
                                     insertbackground=TEXT, relief="flat", font=FONT, width=25)
        self.search_entry.pack(side="right", ipady=9, padx=(8, 3))
        self.search_entry.insert(0, "")
        tk.Button(top, text="⌕", command=self.perform_search, bg=CARD, fg=TEXT, relief="flat",
                  font=("Segoe UI", 15)).pack(side="right")
        self.search_entry.bind("<KeyRelease>", self.schedule_search)
        self.search_entry.bind("<Return>", lambda e: self.perform_search())

        # Navigation / address row
        nav = tk.Frame(self.root, bg=BG)
        nav.pack(fill="x", padx=18, pady=(0, 12))
        for label, command in [("←", self.go_back), ("→", self.go_forward), ("↑", self.go_up), ("⟳", self.refresh)]:
            tk.Button(nav, text=label, command=command, bg=CARD, fg=TEXT, relief="flat",
                      width=4, pady=7, font=("Segoe UI", 12), cursor="hand2").pack(side="left", padx=(0, 5))
        self.path_var = tk.StringVar()
        self.path_entry = tk.Entry(nav, textvariable=self.path_var, bg=CARD, fg=TEXT,
                                   insertbackground=TEXT, relief="flat", font=FONT)
        self.path_entry.pack(side="left", fill="x", expand=True, padx=8, ipady=9)
        self.path_entry.bind("<Return>", self.go_to_path)
        tk.Button(nav, text="Go", command=self.go_to_path, bg=ACCENT, fg="#0B1220",
                  relief="flat", padx=18, pady=7, font=FONT_BOLD).pack(side="left", padx=(0, 8))
        tk.Button(nav, text="Grid", command=lambda: self.set_view("grid"), bg=CARD, fg=TEXT, relief="flat", padx=12, pady=7).pack(side="left", padx=2)
        tk.Button(nav, text="List", command=lambda: self.set_view("list"), bg=CARD, fg=TEXT, relief="flat", padx=12, pady=7).pack(side="left", padx=2)
        tk.Button(nav, text="Gallery", command=self.toggle_gallery, bg=CARD, fg=ACCENT, relief="flat", padx=12, pady=7).pack(side="left", padx=2)
        tk.Button(nav, text="Preview", command=self.toggle_preview, bg=CARD, fg=TEXT, relief="flat", padx=12, pady=7).pack(side="left", padx=2)

        # Main body
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=18, pady=(0, 10))
        self.sidebar = tk.Frame(body, bg=SIDEBAR, width=190)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        tk.Label(self.sidebar, text="WORKSPACE", bg=SIDEBAR, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=16, pady=(18, 8))
        self.nav_items = {}
        locations = [
            ("⌂  Home", Path.home()),
            ("▣  Desktop", Path.home() / "Desktop"),
            ("▤  Documents", Path.home() / "Documents"),
            ("↓  Downloads", Path.home() / "Downloads"),
            ("▧  Pictures", Path.home() / "Pictures"),
            ("♫  Music", Path.home() / "Music"),
            ("▶  Videos", Path.home() / "Videos"),
        ]
        for label, path in locations:
            btn = NavButton(self.sidebar, label, lambda p=path: self.navigate(p))
            btn.pack(fill="x", padx=9, pady=2)
            self.nav_items[label] = (btn, path)
        tk.Label(self.sidebar, text="LIBRARY", bg=SIDEBAR, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=16, pady=(22, 8))
        for label, callback in [
            ("★  Favorites", self.show_favorites),
            ("◷  Recent Files", self.show_recent),
            ("▦  This PC", self.choose_folder),
        ]:
            NavButton(self.sidebar, label, callback).pack(fill="x", padx=9, pady=2)

        self.center = tk.Frame(body, bg=BG)
        self.center.pack(side="left", fill="both", expand=True, padx=(14, 12))
        toolbar = tk.Frame(self.center, bg=BG)
        toolbar.pack(fill="x", pady=(2, 12))
        self.heading = tk.Label(toolbar, text="Home", bg=BG, fg=TEXT, font=FONT_TITLE)
        self.heading.pack(side="left")
        self.count_label = tk.Label(toolbar, text="", bg=BG, fg=MUTED, font=FONT_SMALL)
        self.count_label.pack(side="left", padx=12, pady=(6, 0))
        tk.Button(toolbar, text="＋ New Folder", command=self.create_folder, bg=CARD, fg=TEXT,
                  relief="flat", padx=12, pady=7, cursor="hand2").pack(side="right", padx=(8, 0))
        self.sort_var = tk.StringVar(value="Name (A–Z)")
        sort = ttk.Combobox(toolbar, textvariable=self.sort_var, state="readonly", width=22,
                            values=["Name (A–Z)", "Name (Z–A)", "File Type", "Size (Smallest)", "Size (Largest)", "Date (Newest)", "Date (Oldest)"])
        sort.pack(side="right")
        sort.bind("<<ComboboxSelected>>", lambda e: self.sort_items())

        self.content_wrap = tk.Frame(self.center, bg=BG)
        self.content_wrap.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(self.content_wrap, bg=BG, highlightthickness=0)
        self.vscroll = ttk.Scrollbar(self.content_wrap, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.vscroll.set)
        self.vscroll.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.grid_frame = tk.Frame(self.canvas, bg=BG)
        self.canvas_window = self.canvas.create_window((0, 0), window=self.grid_frame, anchor="nw")
        self.grid_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self.canvas_window, width=e.width))
        self.canvas.bind_all("<MouseWheel>", self._mousewheel)

        self.preview = PreviewPanel(body)
        self.preview.pack(side="right", fill="y")

        # Bottom status bar
        self.status = tk.Label(self.root, text="Ready", bg=SIDEBAR, fg=MUTED,
                               anchor="w", padx=18, pady=9, font=FONT_SMALL)
        self.status.pack(fill="x", side="bottom")

        self.context = tk.Menu(self.root, tearoff=0)
        for label, command in [
            ("Open", self.open_selected), ("Preview", self.preview_selected),
            ("Copy", self.copy_selected), ("Cut", self.cut_selected), ("Paste", self.paste_items),
            ("Move To…", self.move_selected_to), ("Rename", self.rename_selected), ("Delete", self.delete_selected),
            ("Properties", self.show_properties), ("Open Containing Folder", self.open_containing),
        ]:
            self.context.add_command(label=label, command=command)
        self.canvas.bind("<Button-3>", self.show_empty_context)

    def _bind_shortcuts(self):
        self.root.bind("<F5>", lambda e: self.refresh())
        self.root.bind("<F2>", lambda e: self.rename_selected())
        self.root.bind("<Delete>", lambda e: self.delete_selected())
        self.root.bind("<Control-f>", lambda e: self.search_entry.focus_set())
        self.root.bind("<Control-c>", lambda e: self.copy_selected())
        self.root.bind("<Control-x>", lambda e: self.cut_selected())
        self.root.bind("<Control-v>", lambda e: self.paste_items())
        self.root.bind("<Control-a>", lambda e: self.select_all())

    def _mousewheel(self, event):
        try:
            self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        except tk.TclError:
            pass

    def navigate(self, path, add_history=True):
        path = Path(path).expanduser()
        if not path.exists() or not path.is_dir():
            messagebox.showerror(APP_NAME, f"Folder does not exist or cannot be opened:\n{path}")
            return
        self.current_dir = path.resolve()
        if add_history:
            self.history = self.history[:self.history_index+1]
            self.history.append(self.current_dir)
            self.history_index += 1
        self.path_var.set(str(self.current_dir))
        self.heading.config(text=self.current_dir.name or str(self.current_dir))
        self.search_var.set("")
        self.selected.clear()
        self._scan_directory()

    def _scan_directory(self):
        self.scan_token += 1
        token = self.scan_token
        folder = self.current_dir
        self.status.config(text=f"Loading {folder} …")
        def worker():
            try:
                result = self.fm.list_directory(folder, self.show_hidden)
                self.ui_queue.put(("scan", token, result, None))
            except Exception as exc:
                self.ui_queue.put(("scan", token, [], exc))
        threading.Thread(target=worker, daemon=True).start()

    def _process_queue(self):
        try:
            while True:
                message = self.ui_queue.get_nowait()
                kind = message[0]
                if kind == "scan":
                    _, token, result, error = message
                    if token != self.scan_token:
                        continue
                    if error:
                        messagebox.showerror(APP_NAME, str(error))
                        self.status.config(text="Unable to read folder")
                    else:
                        self.items = result
                        self.sort_items()
                elif kind == "search":
                    _, token, result, error = message
                    if token == self.scan_token:
                        self.items = result
                        self.sort_items()
        except queue.Empty:
            pass
        self.root.after(80, self._process_queue)

    def refresh(self):
        self.thumbs.clear()
        self._scan_directory()

    def go_back(self):
        if self.history_index > 0:
            self.history_index -= 1
            self.navigate(self.history[self.history_index], add_history=False)

    def go_forward(self):
        if self.history_index < len(self.history)-1:
            self.history_index += 1
            self.navigate(self.history[self.history_index], add_history=False)

    def go_up(self):
        parent = self.current_dir.parent
        if parent != self.current_dir:
            self.navigate(parent)

    def go_to_path(self, event=None):
        self.navigate(self.path_var.get())

    def choose_folder(self):
        folder = filedialog.askdirectory(initialdir=self.current_dir, title="Choose a folder")
        if folder:
            self.navigate(folder)

    def schedule_search(self, event=None):
        if self.search_after:
            self.root.after_cancel(self.search_after)
        self.search_after = self.root.after(350, self.perform_search)

    def perform_search(self):
        query = self.search_var.get().strip()
        if not query:
            self._scan_directory()
            return
        self.scan_token += 1
        token = self.scan_token
        folder = self.current_dir
        self.status.config(text=f"Searching in {folder} …")
        def worker():
            try:
                results = self.fm.search(folder, query, recursive=self.recursive_search, show_hidden=self.show_hidden)
                self.ui_queue.put(("search", token, results, None))
            except Exception as exc:
                self.ui_queue.put(("search", token, [], exc))
        threading.Thread(target=worker, daemon=True).start()

    def sort_items(self):
        mode = self.sort_var.get()
        def stat_key(p):
            st = safe_stat(p)
            return st.st_size if st and p.is_file() else 0
        def date_key(p):
            st = safe_stat(p)
            return st.st_mtime if st else 0
        folders = [p for p in self.items if p.is_dir()]
        files = [p for p in self.items if not p.is_dir()]
        if mode == "Name (Z–A)":
            key, reverse = lambda p: p.name.casefold(), True
        elif mode == "File Type":
            key, reverse = lambda p: (p.suffix.casefold(), p.name.casefold()), False
        elif mode == "Size (Smallest)":
            key, reverse = stat_key, False
        elif mode == "Size (Largest)":
            key, reverse = stat_key, True
        elif mode == "Date (Newest)":
            key, reverse = date_key, True
        elif mode == "Date (Oldest)":
            key, reverse = date_key, False
        else:
            key, reverse = lambda p: p.name.casefold(), False
        self.visible_items = sorted(folders, key=lambda p: p.name.casefold()) + sorted(files, key=key, reverse=reverse)
        self.render_items()

    def set_view(self, mode):
        self.view_mode = mode
        self.gallery_mode = False
        self.render_items()

    def toggle_gallery(self):
        self.gallery_mode = not self.gallery_mode
        if self.gallery_mode:
            self.view_mode = "grid"
        self.render_items()

    def toggle_preview(self):
        self.preview_visible = not self.preview_visible
        if self.preview_visible:
            self.preview.pack(side="right", fill="y")
        else:
            self.preview.pack_forget()

    def render_items(self):
        for child in self.grid_frame.winfo_children():
            child.destroy()
        self.photos.clear()
        if self.gallery_mode:
            display_items = [p for p in self.visible_items if is_image(p, IMAGE_EXTENSIONS)]
        else:
            display_items = self.visible_items
        self.count_label.config(text=f"{len(display_items)} items")
        if self.view_mode == "list" and not self.gallery_mode:
            self._render_list(display_items)
        else:
            self._render_grid(display_items)
        self.status.config(text=f"{len(self.items)} items   •   {len(self.selected)} selected   •   {self.current_dir}")

    def _render_grid(self, items):
        width = max(300, self.canvas.winfo_width())
        columns = max(2, min(7, width // (240 if self.gallery_mode else 170)))
        for col in range(columns):
            self.grid_frame.grid_columnconfigure(col, weight=1)
        for index, path in enumerate(items):
            row, col = divmod(index, columns)
            photo = None
            if path.is_file() and is_image(path, IMAGE_EXTENSIONS):
                size = GALLERY_THUMB_SIZE if self.gallery_mode else THUMB_SIZE
                try:
                    image = self.thumbs.get(path, size)
                    photo = ImageTk.PhotoImage(image)
                    self.photos.append(photo)
                except Exception:
                    pass
            card = FileCard(self.grid_frame, path, item_icon(path), path in self.selected,
                            self.select_item, self.open_path, photo, self.gallery_mode)
            card.grid(row=row, column=col, padx=7, pady=7, sticky="n")
            card.bind("<Button-3>", lambda e, p=path: self.show_item_context(e, p))
            for child in card.winfo_children():
                child.bind("<Button-3>", lambda e, p=path: self.show_item_context(e, p))

    def _render_list(self, items):
        tree = ttk.Treeview(self.grid_frame, columns=("type", "size", "modified"), show="tree headings", selectmode="extended")
        tree.heading("#0", text="Name")
        tree.heading("type", text="Type")
        tree.heading("size", text="Size")
        tree.heading("modified", text="Date Modified")
        tree.column("#0", width=260, anchor="w")
        tree.column("type", width=120)
        tree.column("size", width=100, anchor="e")
        tree.column("modified", width=170)
        tree.pack(fill="both", expand=True)
        for path in items:
            st = safe_stat(path)
            size = format_size(st.st_size) if st and path.is_file() else "—"
            tree.insert("", "end", iid=str(path), text=f"{item_icon(path)}  {path.name}",
                        values=(file_type(path), size, modified_string(path)))
        tree.bind("<<TreeviewSelect>>", lambda e: self._tree_selection(tree))
        tree.bind("<Double-1>", lambda e: self._tree_open(tree))
        tree.bind("<Button-3>", lambda e: self._tree_context(e, tree))

    def _tree_selection(self, tree):
        self.selected = {Path(p) for p in tree.selection()}
        if len(self.selected) == 1:
            self.update_preview(next(iter(self.selected)))
        self._update_status()

    def _tree_open(self, tree):
        selection = tree.selection()
        if selection:
            self.open_path(Path(selection[0]))

    def _tree_context(self, event, tree):
        row = tree.identify_row(event.y)
        if row:
            if row not in tree.selection():
                tree.selection_set(row)
            self.selected = {Path(p) for p in tree.selection()}
            self.context.tk_popup(event.x_root, event.y_root)

    def select_item(self, path):
        if path in self.selected:
            self.selected.remove(path)
        else:
            self.selected.add(path)
        self.render_items()
        if len(self.selected) == 1:
            self.update_preview(path)
        else:
            self.preview.show_info(f"{len(self.selected)} items selected", "Multiple selection")

    def select_all(self):
        self.selected = set(self.visible_items)
        self.render_items()

    def update_preview(self, path):
        try:
            st = path.stat()
            lines = [file_type(path), f"Size: {format_size(st.st_size) if path.is_file() else '—'}",
                     f"Modified: {modified_string(path)}", f"Location: {path.parent}"]
            photo = None
            if path.is_file() and is_image(path, IMAGE_EXTENSIONS):
                with Image.open(path) as im:
                    im = ImageOps.exif_transpose(im)
                    dimensions = im.size
                    lines.insert(1, f"Dimensions: {dimensions[0]} × {dimensions[1]} px")
                    im.thumbnail((235, 190), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(im.convert("RGB"))
                self.preview.show_info(path.name, "\n".join(lines), photo)
            else:
                self.preview.show_info(path.name, "\n".join(lines), None)
        except Exception as exc:
            self.preview.show_info(path.name, f"Unable to read item information.\n{exc}")

    def open_path(self, path):
        try:
            if path.is_dir():
                self.navigate(path)
            else:
                self.fm.open_path(path)
                self.recent.insert(0, path)
                self.recent = self.recent[:100]
        except Exception as exc:
            messagebox.showerror(APP_NAME, f"Could not open item:\n{exc}")

    def open_selected(self):
        if len(self.selected) == 1:
            self.open_path(next(iter(self.selected)))

    def preview_selected(self):
        paths = sorted([p for p in self.selected if p.is_file() and is_image(p, IMAGE_EXTENSIONS)])
        if paths:
            path = paths[0]
            all_images = [p for p in self.visible_items if p.is_file() and is_image(p, IMAGE_EXTENSIONS)]
            ImageViewer(self.root, all_images, all_images.index(path))

    def copy_selected(self):
        self.fm.clipboard = list(self.selected)
        self.fm.clipboard_mode = "copy"
        self.status.config(text=f"Copied {len(self.selected)} item(s)")

    def cut_selected(self):
        self.fm.clipboard = list(self.selected)
        self.fm.clipboard_mode = "move"
        self.status.config(text=f"Cut {len(self.selected)} item(s)")

    def paste_items(self):
        if not self.fm.clipboard:
            return
        try:
            if self.fm.clipboard_mode == "copy":
                self.fm.copy_items(self.fm.clipboard, self.current_dir)
            else:
                self.fm.move_items(self.fm.clipboard, self.current_dir)
                self.fm.clipboard = []
            self.refresh()
        except Exception as exc:
            messagebox.showerror(APP_NAME, f"Paste failed:\n{exc}")

    def move_selected_to(self):
        if not self.selected:
            messagebox.showinfo(APP_NAME, "Select one or more items to move.")
            return
        destination = filedialog.askdirectory(initialdir=self.current_dir, title="Choose move destination")
        if not destination:
            return
        try:
            self.fm.move_items(list(self.selected), destination)
            self.selected.clear()
            self.refresh()
        except Exception as exc:
            messagebox.showerror(APP_NAME, f"Move failed:\n{exc}")

    def create_folder(self):
        name = simpledialog.askstring("New Folder", "Enter folder name:", parent=self.root)
        if name:
            try:
                self.fm.create_folder(self.current_dir, name)
                self.refresh()
            except Exception as exc:
                messagebox.showerror(APP_NAME, str(exc))

    def rename_selected(self):
        if len(self.selected) != 1:
            messagebox.showinfo(APP_NAME, "Select exactly one item to rename.")
            return
        path = next(iter(self.selected))
        name = simpledialog.askstring("Rename", "New name:", initialvalue=path.name, parent=self.root)
        if name:
            try:
                new_path = self.fm.rename(path, name)
                self.selected = {new_path}
                self.refresh()
            except Exception as exc:
                messagebox.showerror(APP_NAME, f"Rename failed:\n{exc}")

    def delete_selected(self):
        if not self.selected:
            return
        count = len(self.selected)
        if not messagebox.askyesno("Confirm Delete", f"Permanently delete {count} selected item(s)?\n\nThis cannot be undone."):
            return
        try:
            self.fm.delete_items(list(self.selected))
            self.selected.clear()
            self.refresh()
        except Exception as exc:
            messagebox.showerror(APP_NAME, f"Delete failed:\n{exc}")

    def show_properties(self):
        if len(self.selected) != 1:
            return
        path = next(iter(self.selected))
        try:
            data = self.fm.properties(path)
            st = path.stat()
            lines = [f"Name: {data['name']}", f"Type: {data['type']}",
                     f"Size: {format_size(st.st_size) if path.is_file() else '—'}",
                     f"Location: {data['location']}", f"Modified: {modified_string(path)}",
                     f"Created: {__import__('datetime').datetime.fromtimestamp(st.st_ctime)}"]
            if path.is_file() and is_image(path, IMAGE_EXTENSIONS):
                with Image.open(path) as im:
                    lines.insert(3, f"Dimensions: {im.width} × {im.height} px")
            messagebox.showinfo("Properties", "\n\n".join(lines))
        except Exception as exc:
            messagebox.showerror(APP_NAME, str(exc))

    def open_containing(self):
        if len(self.selected) == 1:
            try:
                self.fm.open_containing_folder(next(iter(self.selected)))
            except Exception as exc:
                messagebox.showerror(APP_NAME, str(exc))

    def show_item_context(self, event, path):
        if path not in self.selected:
            self.selected = {path}
            self.render_items()
        self.context.tk_popup(event.x_root, event.y_root)

    def show_empty_context(self, event):
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="New Folder", command=self.create_folder)
        menu.add_command(label="Refresh", command=self.refresh)
        menu.add_separator()
        menu.add_command(label="Grid View", command=lambda: self.set_view("grid"))
        menu.add_command(label="List View", command=lambda: self.set_view("list"))
        menu.add_command(label="Gallery Mode", command=self.toggle_gallery)
        menu.add_separator()
        menu.add_command(label="Sort By", command=lambda: self.sort_items())
        menu.tk_popup(event.x_root, event.y_root)

    def show_favorites(self):
        if not self.favorites:
            messagebox.showinfo(APP_NAME, "No favorites yet.\nUse Settings → Add Current Folder to Favorites.")
            return
        self.items = [p for p in self.favorites if p.exists()]
        self.sort_items()

    def show_recent(self):
        self.items = [p for p in self.recent if p.exists()]
        self.sort_items()
        self.heading.config(text="Recent Files")

    def settings_menu(self):
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Add Current Folder to Favorites", command=self.add_favorite)
        menu.add_command(label="Choose Folder…", command=self.choose_folder)
        menu.add_checkbutton(label="Show Hidden Files", command=self.toggle_hidden)
        menu.add_checkbutton(label="Search Subfolders", command=self.toggle_recursive)
        menu.add_command(label="Clear Thumbnail Cache", command=self.clear_cache)
        menu.tk_popup(self.root.winfo_pointerx(), self.root.winfo_pointery())

    def add_favorite(self):
        if self.current_dir not in self.favorites:
            self.favorites.append(self.current_dir)
            messagebox.showinfo(APP_NAME, "Current folder added to Favorites.")

    def toggle_hidden(self):
        self.show_hidden = not self.show_hidden
        self.refresh()

    def toggle_recursive(self):
        self.recursive_search = not self.recursive_search

    def clear_cache(self):
        self.thumbs.clear()
        self.refresh()

    def _update_status(self):
        selected_size = 0
        for p in self.selected:
            st = safe_stat(p)
            if st and p.is_file():
                selected_size += st.st_size
        suffix = f"   •   Selected size: {format_size(selected_size)}" if self.selected else ""
        self.status.config(text=f"{len(self.items)} items   •   {len(self.selected)} selected{suffix}   •   {self.current_dir}")

    def on_close(self):
        self.thumbs.clear()
        self.root.destroy()

def main():
    root = tk.Tk()
    ZaBirFileExplorer(root)
    root.mainloop()

if __name__ == "__main__":
    main()
