<div align="center">

# 📂 File Explorer

### 📁 A Modern Desktop File Manager Built with Python, Tkinter & Pillow

**File Explorer** is a modern, feature-rich desktop file management application developed using Python, Tkinter, and Pillow. It provides an elegant Windows 11-inspired interface with a dark glass-inspired theme, efficient file navigation, image thumbnails, image previews, and powerful file management capabilities.

The application is designed to provide a smooth and visually appealing file browsing experience while maintaining reliable interaction with the real filesystem.

</div>

---

## 📸 Project Overview

File Explorer combines the functionality of traditional file managers with the visual experience of modern desktop applications.

### Key Highlights

- Modern dark-themed user interface.
- Windows 11-inspired navigation.
- Grid and list file browsing.
- Dedicated image gallery mode.
- High-quality image thumbnails using Pillow.
- Built-in image preview and viewer.
- File and folder management.
- Dynamic file searching.
- Multiple sorting options.
- Favorites and recent files.
- Keyboard shortcuts.
- Background directory scanning.

---

## ✨ Features

### 1. Modern User Interface

- Professional dark interface.
- Segoe UI typography.
- Modern navigation sidebar.
- Consistent spacing and alignment.
- Responsive window layout.
- Attractive file and folder cards.
- Active and hover states.

### 2. File Navigation

Browse your computer using:

- Home
- Desktop
- Documents
- Downloads
- Pictures
- Music
- Videos
- This PC
- Favorites
- Recent Files

Additional navigation controls:

- Back
- Forward
- Up one folder
- Refresh
- Address/path bar

You can also enter a directory path manually.

### 3. File Viewing Modes

**Grid View**

- Displays files and folders as cards.
- Shows image thumbnails.
- Displays filenames.
- Supports item selection.
- Provides double-click navigation.

**List View**

Displays files in a structured table with:

- Name
- Type
- Size
- Date Modified

**Gallery Mode**

- Displays images in a dedicated thumbnail grid.
- Supports image selection.
- Provides larger image thumbnails.
- Works with supported image formats.

### 4. Image Thumbnail System

Powered by Pillow.

Supported image formats:

- JPG
- JPEG
- PNG
- GIF
- BMP
- WEBP
- TIFF
- ICO

Capabilities:

- Automatic image detection.
- High-quality thumbnail generation.
- Aspect ratio preservation.
- EXIF orientation correction.
- Thumbnail caching.
- Corrupted image handling.
- Background thumbnail preparation.

### 5. Image Preview and Viewer

Preview images without opening another application.

Image information includes:

- Filename
- Image format
- Image dimensions
- File size
- Date modified

The separate image viewer includes:

- Previous image.
- Next image.
- Zoom in.
- Zoom out.
- Full-screen mode.

### 6. File Search

Search files and folders by name.

Features:

- Case-insensitive searching.
- Dynamic search updates.
- Current-directory searching.
- Optional recursive searching.
- Background search execution.

### 7. Sorting Options

Sort files and folders by:

1. Name (A–Z)
2. Name (Z–A)
3. File Type
4. File Size (Smallest to Largest)
5. File Size (Largest to Smallest)
6. Date Modified (Newest First)
7. Date Modified (Oldest First)

Folders appear before files.

### 8. File Management

Perform actual filesystem operations.

| Operation | Description |
|---|---|
| Create Folder | Create a new directory |
| Rename | Rename files and folders |
| Copy | Copy selected items |
| Cut | Prepare items for moving |
| Paste | Copy or move items into the current folder |
| Delete | Permanently delete selected items |
| Open | Open files with their default applications |
| Properties | View file and folder information |
| Open Containing Folder | Locate an item in its parent directory |

### 9. Additional Features

- Favorites.
- Recent Files.
- Hidden file visibility.
- Multi-file selection.
- Right-click context menus.
- Keyboard shortcuts.
- Thumbnail cache management.
- File information panel.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.12+ | Core programming language |
| Tkinter | Desktop graphical interface |
| Pillow (PIL) | Image processing and thumbnails |
| pathlib | Cross-platform path management |
| os | Filesystem access |
| shutil | Copying, moving, and deleting |
| threading | Background tasks |
| queue | Safe communication with the UI thread |
| tkinter.filedialog | Folder selection |
| tkinter.messagebox | Notifications and confirmations |

No additional GUI framework is required.

---

## 📁 Project Structure

```text
File-Explorer/
│
├── main.py
│
├── config.py
│
├── file_manager.py
│
├── thumbnail_manager.py
│
├── image_viewer.py
│
├── ui_components.py
│
├── utils.py
│
├── requirements.txt
│
├── README.md
│
└── assets/
    │
    └── icons/
```

### Module Description

| File | Description |
|---|---|
| `main.py` | Main application entry point and UI controller |
| `config.py` | Application settings, colors, fonts, and dimensions |
| `file_manager.py` | Filesystem operations and directory management |
| `thumbnail_manager.py` | Pillow thumbnail generation and caching |
| `image_viewer.py` | Image preview, zoom, and full-screen viewer |
| `ui_components.py` | Reusable graphical interface components |
| `utils.py` | Helper functions for file information and formatting |
| `requirements.txt` | Required Python packages |
| `README.md` | Project documentation |

---

## 💻 System Requirements

### Minimum Requirements

- Operating System: Windows 10 or Windows 11.
- Python: Version 3.12 or newer.
- RAM: 4 GB.
- Storage: 100 MB available space.
- Display: Minimum resolution of 1000 × 650.

### Required Software

- Python 3.12+
- Visual Studio Code (recommended).
- Python extension for VS Code.
- Pillow library.

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Function |
|---|---|
| F5 | Refresh current directory |
| F2 | Rename selected item |
| Delete | Delete selected items |
| Ctrl + C | Copy selected items |
| Ctrl + X | Cut selected items |
| Ctrl + V | Paste copied or cut items |
| Ctrl + A | Select all visible items |
| Ctrl + F | Focus search field |
| Enter | Execute search or navigate path |
| Double-click | Open file or folder |
| Left Arrow | Previous image in viewer |
| Right Arrow | Next image in viewer |
| Mouse Wheel | Zoom image in viewer |

---

## 🚀 How to Use

### Browse Folders

Select a location from the left navigation sidebar or enter a directory path in the address bar.

### View Files

Use Grid or List to change the file display layout.

### Browse Images

Select Gallery to display supported images in a dedicated gallery layout.

### Preview an Image

Select an image to display its information in the right preview panel.

Use the image viewer for larger previews, zooming, and full-screen viewing.

### Search Files

Type a filename or part of a filename into the search field.

Enable recursive searching from the settings menu to include subdirectories.

### Manage Files

Select one or more items and use the right-click context menu or keyboard shortcuts to perform file operations.

### Manage Favorites

Open Settings and select **Add Current Folder to Favorites**.

---

## ⚡ Performance and Reliability

The application incorporates several performance considerations:

- Background directory scanning.
- Thread-safe communication through a queue.
- Thumbnail caching.
- Lazy thumbnail generation during rendering.
- Efficient directory enumeration using `os.scandir()`.
- EXIF-aware image loading.
- Controlled Pillow image references.
- Error handling for inaccessible files and folders.

Tkinter widget updates are performed on the main application thread.

---

## ⚠️ Known Limitations

This is an initial release, and some advanced features are planned for future versions.

- Favorites are not permanently saved.
- Recent Files are session-based.
- Thumbnail caching is currently in memory.
- Large copy, move, and delete operations can temporarily block the interface.
- Gallery images are not yet grouped into date-based sections.
- File deletion is permanent and does not use the Windows Recycle Bin.
- Drag-and-drop functionality is not implemented.
- The interface uses Unicode icons rather than a complete custom icon library.

---

## 🔒 Safety Notice

File Explorer works directly with your computer's filesystem.

Please be careful when using file operations.

- Deleted files are permanently removed.
- Avoid moving or deleting system files.
- Verify the destination before copying or moving important folders.
- Keep backups of important data.

---

## 👨‍💻 Developer

<p align="center">
  <b>Zabir Hasan</b>
  <br />
  Python Developer | Machine Learning Enthusiast
  <br />
  🌐 <a href="https://www.zabirhasan.com">www.zabirhasan.com</a>
</p>

---

