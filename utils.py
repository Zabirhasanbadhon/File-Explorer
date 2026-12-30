"""Small, UI-independent helpers."""
from pathlib import Path
from datetime import datetime
import os

def format_size(size):
    value = float(size)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024 or unit == "TB":
            return f"{value:.0f} {unit}" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} TB"

def modified_string(path):
    try:
        return datetime.fromtimestamp(Path(path).stat().st_mtime).strftime("%d %b %Y  %H:%M")
    except OSError:
        return "Unavailable"

def file_type(path):
    p = Path(path)
    if p.is_dir():
        return "File folder"
    return (p.suffix[1:].upper() + " file") if p.suffix else "File"

def item_icon(path):
    p = Path(path)
    if p.is_dir():
        return "📁"
    ext = p.suffix.lower()
    if ext in {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tif", ".tiff", ".ico"}:
        return "🖼"
    if ext in {".mp3", ".wav", ".flac", ".m4a"}:
        return "🎵"
    if ext in {".mp4", ".mkv", ".mov", ".avi"}:
        return "🎬"
    if ext in {".zip", ".rar", ".7z", ".tar", ".gz"}:
        return "🗜"
    if ext in {".py", ".js", ".html", ".css", ".json", ".xml"}:
        return "⌘"
    if ext in {".pdf"}:
        return "📕"
    if ext in {".doc", ".docx", ".txt", ".rtf"}:
        return "📄"
    if ext in {".xls", ".xlsx", ".csv"}:
        return "📊"
    if ext in {".exe", ".msi"}:
        return "⚙"
    return "📄"

def is_image(path, extensions):
    return Path(path).suffix.lower() in extensions

def safe_stat(path):
    try:
        return Path(path).stat()
    except OSError:
        return None
