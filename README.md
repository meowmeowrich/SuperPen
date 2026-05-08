# SuperPen 🖋️

**SuperPen** is a lightweight, click-through screen overlay drawing tool designed specifically for traders. It allows you to draw trend lines, parallel channels, and bounce patterns directly on top of your trading platform (TradingView, MT4/5, Web charts) without interfering with your ability to interact with the software underneath.

## ✨ Features

- **Transparent Overlay**: Draw anywhere on your screen.
- **Click-Through Mode**: Toggle between drawing and interacting with windows underneath.
- **Trader-Focused Tools**:
  - **Pen (✎)**: Freehand drawing for quick notes.
  - **Line (╱)**: Straight lines for support and resistance.
  - **Parallel Lines (〓)**: Draw two parallel lines simultaneously—perfect for channels.
  - **Bounce Tool (∧)**: Create V-shapes to mark price rejections.
- **Minimalist UI**: A tiny, draggable toolbar that stays out of your way.
- **Global Hotkeys**: Control the app without clicking the toolbar.
- **Ultra Lightweight**: Built with standard Python libraries to ensure maximum performance.

## ⌨️ Hotkeys

| Shortcut | Action |
|----------|--------|
| `Ctrl + Shift + X` | Toggle Draw / Click-through Mode |
| `Ctrl + Shift + C` | Clear all drawings |
| `Ctrl + Z` | Undo last action |
| `Esc` (In UI) | Emergency Exit (Close App) |

## 🚀 Installation & Setup

### Prerequisites
- Python 3.x
- Pip

### Setup
1. Clone the repository or download the script.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   python superpen.py
   ```

## 🛠️ How to Compile to .exe (Windows)

To make SuperPen a standalone executable that you can use anywhere:

1. Install PyInstaller:
   ```bash
   pip install pyinstaller
   ```
2. Compile the script:
   ```bash
   pyinstaller --noconsole --onefile --hidden-import=pynput.keyboard._win32 --hidden-import=pynput.mouse._win32 superpen.py
   ```
3. Your `.exe` will be in the `dist` folder!

## 📜 Requirements
- `pynput`: For global hotkey support.
- `screeninfo`: For multi-monitor support (optional but recommended for future expansion).
- `tkinter`: (Built-in) For the GUI.

---
**Happy Trading!** 📈
