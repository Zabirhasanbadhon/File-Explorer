"""Filesystem access layer. No Tkinter dependencies."""
from pathlib import Path
import os
import shutil
import subprocess
import sys

class FileManager:
    def __init__(self):
        self.clipboard = []
        self.clipboard_mode = "copy"

    def list_directory(self, folder, show_hidden=False):
        folder = Path(folder).expanduser()
        items = []
        with os.scandir(folder) as entries:
            for entry in entries:
                try:
                    if not show_hidden and entry.name.startswith("."):
                        continue
                    items.append(Path(entry.path))
                except OSError:
                    continue
        return items

    def search(self, folder, query, recursive=False, show_hidden=False):
        folder = Path(folder)
        query = query.casefold()
        matches = []
        iterator = folder.rglob("*") if recursive else folder.iterdir()
        for path in iterator:
            try:
                if not show_hidden and any(part.startswith(".") for part in path.relative_to(folder).parts):
                    continue
                if query in path.name.casefold():
                    matches.append(path)
            except (OSError, ValueError):
                continue
        return matches

    def create_folder(self, parent, name):
        target = Path(parent) / name.strip()
        if not name.strip():
            raise ValueError("Folder name cannot be empty.")
        target.mkdir()
        return target

    def rename(self, path, new_name):
        path = Path(path)
        if not new_name.strip() or new_name in {".", ".."}:
            raise ValueError("Enter a valid name.")
        if Path(new_name).name != new_name or any(c in new_name for c in '<>:"/\\|?*'):
            raise ValueError("The name contains invalid characters.")
        target = path.with_name(new_name)
        if target.exists() and target != path:
            raise FileExistsError(f"{target.name} already exists.")
        return path.rename(target)

    def copy_items(self, paths, destination):
        destination = Path(destination)
        results = []
        for source in paths:
            source = Path(source)
            target = destination / source.name
            if target.exists():
                raise FileExistsError(f"{target.name} already exists in destination.")
            if source.is_dir():
                shutil.copytree(source, target)
            else:
                shutil.copy2(source, target)
            results.append(target)
        return results

    def move_items(self, paths, destination):
        destination = Path(destination)
        results = []
        for source in paths:
            source = Path(source)
            target = destination / source.name
            if target.exists():
                raise FileExistsError(f"{target.name} already exists in destination.")
            results.append(Path(shutil.move(str(source), str(target))))
        return results

    def delete_items(self, paths):
        for path in paths:
            path = Path(path)
            if path.is_dir() and not path.is_symlink():
                shutil.rmtree(path)
            else:
                path.unlink()

    def open_path(self, path):
        path = str(Path(path))
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])

    def open_containing_folder(self, path):
        path = Path(path)
        if sys.platform == "win32":
            subprocess.Popen(["explorer", "/select,", str(path)])
        else:
            self.open_path(path.parent)

    def properties(self, path):
        p = Path(path)
        st = p.stat()
        return {
            "name": p.name,
            "type": "Folder" if p.is_dir() else (p.suffix.upper() or "File"),
            "size": st.st_size if p.is_file() else None,
            "location": str(p.parent),
            "modified": st.st_mtime,
            "created": st.st_ctime,
        }
