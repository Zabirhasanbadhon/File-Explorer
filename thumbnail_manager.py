"""Asynchronous Pillow thumbnail generation with an in-memory cache."""
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
import threading

class ThumbnailManager:
    def __init__(self, max_cache=350):
        self.cache = {}
        self.lock = threading.Lock()
        self.max_cache = max_cache

    def _key(self, path, size):
        p = Path(path)
        try:
            st = p.stat()
            return (str(p), st.st_mtime_ns, st.st_size, tuple(size))
        except OSError:
            return (str(p), 0, 0, tuple(size))

    def get(self, path, size):
        key = self._key(path, size)
        with self.lock:
            cached = self.cache.get(key)
            if cached is not None:
                return cached.copy()
        try:
            with Image.open(path) as source:
                source.seek(0)
                image = ImageOps.exif_transpose(source).convert("RGB")
                image.thumbnail(size, Image.Resampling.LANCZOS)
                canvas = Image.new("RGB", size, "#263449")
                x = (size[0] - image.width) // 2
                y = (size[1] - image.height) // 2
                canvas.paste(image, (x, y))
        except Exception:
            canvas = Image.new("RGB", size, "#263449")
            draw = ImageDraw.Draw(canvas)
            draw.text((size[0]//2 - 9, size[1]//2 - 12), "?", fill="#94A3B8")
        with self.lock:
            self.cache[key] = canvas.copy()
            if len(self.cache) > self.max_cache:
                self.cache.pop(next(iter(self.cache)))
        return canvas

    def clear(self):
        with self.lock:
            self.cache.clear()
