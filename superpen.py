import tkinter as tk
from tkinter import colorchooser
import sys
import os
import math
import threading
from pynput import keyboard

class SuperPen:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("SuperPen Overlay")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)

        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        self.root.geometry(f"{screen_width}x{screen_height}+0+0")

        if sys.platform == "win32":
            self.root.attributes("-transparentcolor", "white")
            self.bg_color = "white"
        else:
            self.root.attributes("-alpha", 0.3)
            self.bg_color = "white"

        self.canvas = tk.Canvas(self.root, bg=self.bg_color, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        # Drawing State
        self.current_tool = "pen"
        self.color = "#FF0000"
        self.thickness = 2
        self.history = []
        self.current_items = []
        self.is_drawing_mode = True

        self.start_x = 0
        self.start_y = 0

        # Bindings
        self.canvas.bind("<Button-1>", self.on_button_press)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_button_release)

        self.create_toolbar()
        self.setup_windows_clickthrough()
        self.start_hotkey_listener()

    def setup_windows_clickthrough(self):
        if sys.platform == "win32":
            import ctypes
            self.user32 = ctypes.windll.user32
            self.GWL_EXSTYLE = -20
            self.WS_EX_LAYERED = 0x00080000
            self.WS_EX_TRANSPARENT = 0x00000020

    def set_click_through(self, enabled):
        if sys.platform != "win32": return
        hwnd = int(self.root.frame(), 16)
        style = self.user32.GetWindowLongW(hwnd, self.GWL_EXSTYLE)
        if enabled:
            self.user32.SetWindowLongW(hwnd, self.GWL_EXSTYLE, style | self.WS_EX_LAYERED | self.WS_EX_TRANSPARENT)
        else:
            self.user32.SetWindowLongW(hwnd, self.GWL_EXSTYLE, style & ~self.WS_EX_TRANSPARENT)

    def create_toolbar(self):
        self.toolbar = tk.Toplevel(self.root)
        self.toolbar.overrideredirect(True)
        self.toolbar.attributes("-topmost", True)
        self.toolbar.geometry("60x420+50+50")
        self.toolbar.configure(bg="#2c3e50")

        self.toolbar.bind("<Button-1>", self.start_move)
        self.toolbar.bind("<B1-Motion>", self.do_move)

        title = tk.Label(self.toolbar, text="SP", fg="white", bg="#34495e", font=("Arial", 10, "bold"))
        title.pack(fill="x", pady=2)

        tools = [("✎", "pen"), ("╱", "line"), ("〓", "parallel"), ("∧", "bounce")]
        for icon, name in tools:
            btn = tk.Button(self.toolbar, text=icon, font=("Arial", 14),
                            command=lambda n=name: self.set_tool(n),
                            bg="#34495e", fg="white", bd=0, activebackground="#1abc9c")
            btn.pack(fill="x", padx=5, pady=2)

        self.color_indicator = tk.Label(self.toolbar, bg=self.color, height=1)
        self.color_indicator.pack(fill="x", padx=10, pady=5)

        pick_btn = tk.Button(self.toolbar, text="🎨", command=self.pick_color, bg="#34495e", fg="white", bd=0)
        pick_btn.pack(fill="x", padx=5, pady=2)

        tk.Label(self.toolbar, text="Size", fg="white", bg="#2c3e50", font=("Arial", 8)).pack()
        self.thick_scale = tk.Scale(self.toolbar, from_=1, to=10, orient="horizontal",
                                    bg="#2c3e50", fg="white", highlightthickness=0,
                                    command=self.set_thickness)
        self.thick_scale.set(self.thickness)
        self.thick_scale.pack(fill="x", padx=5)

        self.mode_btn = tk.Button(self.toolbar, text="DRAW", command=self.toggle_mode,
                                  bg="#e74c3c", fg="white", bd=0)
        self.mode_btn.pack(fill="x", padx=5, pady=10)

        tk.Button(self.toolbar, text="↶", command=self.undo, bg="#34495e", fg="white", bd=0).pack(fill="x", padx=5, pady=2)
        tk.Button(self.toolbar, text="🗑", command=self.clear_canvas, bg="#34495e", fg="white", bd=0).pack(fill="x", padx=5, pady=2)
        tk.Button(self.toolbar, text="✕", command=self.root.quit, bg="#c0392b", fg="white", bd=0).pack(fill="x", padx=5, pady=5)

    def start_hotkey_listener(self):
        def on_press(key):
            try:
                # Ctrl+Shift+X to toggle mode
                if key == keyboard.Key.esc: # Emergency exit
                    # self.root.quit() # Better not to quit on ESC by default
                    pass
            except AttributeError:
                pass

        def on_activate_toggle():
            self.root.after(0, self.toggle_mode)

        def on_activate_clear():
            self.root.after(0, self.clear_canvas)

        def on_activate_undo():
            self.root.after(0, self.undo)

        self.listener = keyboard.GlobalHotKeys({
            '<ctrl>+<shift>+x': on_activate_toggle,
            '<ctrl>+<shift>+c': on_activate_clear,
            '<ctrl>+z': on_activate_undo
        })
        self.listener.start()

    def set_tool(self, tool):
        self.current_tool = tool

    def set_thickness(self, val):
        self.thickness = int(val)

    def pick_color(self):
        color = colorchooser.askcolor(title="Select Color")[1]
        if color:
            self.color = color
            self.color_indicator.configure(bg=color)

    def toggle_mode(self):
        self.is_drawing_mode = not self.is_drawing_mode
        if self.is_drawing_mode:
            self.mode_btn.configure(text="DRAW", bg="#e74c3c")
            self.set_click_through(False)
            self.root.attributes("-alpha", 0.3 if sys.platform != "win32" else 1.0)
            self.root.lift()
        else:
            self.mode_btn.configure(text="CLICK", bg="#2ecc71")
            self.set_click_through(True)
            if sys.platform != "win32":
                self.root.attributes("-alpha", 0.1)

    def start_move(self, event):
        self.x = event.x
        self.y = event.y

    def do_move(self, event):
        deltax = event.x - self.x
        deltay = event.y - self.y
        x = self.toolbar.winfo_x() + deltax
        y = self.toolbar.winfo_y() + deltay
        self.toolbar.geometry(f"+{x}+{y}")

    def undo(self, event=None):
        if self.history:
            items = self.history.pop()
            for item in items:
                self.canvas.delete(item)

    def clear_canvas(self, event=None):
        self.canvas.delete("all")
        self.history = []

    def on_button_press(self, event):
        if not self.is_drawing_mode: return
        self.start_x = event.x
        self.start_y = event.y
        self.current_items = []

        if self.current_tool == "line":
            item = self.canvas.create_line(self.start_x, self.start_y, self.start_x, self.start_y,
                                          fill=self.color, width=self.thickness, capstyle=tk.ROUND)
            self.current_items.append(item)
        elif self.current_tool == "parallel":
            l1 = self.canvas.create_line(self.start_x, self.start_y, self.start_x, self.start_y,
                                          fill=self.color, width=self.thickness)
            offset = 40
            l2 = self.canvas.create_line(self.start_x, self.start_y + offset, self.start_x, self.start_y + offset,
                                          fill=self.color, width=self.thickness)
            self.current_items.extend([l1, l2])
        elif self.current_tool == "bounce":
            l1 = self.canvas.create_line(self.start_x, self.start_y, self.start_x, self.start_y,
                                          fill=self.color, width=self.thickness)
            l2 = self.canvas.create_line(self.start_x, self.start_y, self.start_x, self.start_y,
                                          fill=self.color, width=self.thickness)
            self.current_items.extend([l1, l2])

    def on_mouse_drag(self, event):
        if not self.is_drawing_mode: return
        if self.current_tool == "pen":
            item = self.canvas.create_line(self.start_x, self.start_y, event.x, event.y,
                                          fill=self.color, width=self.thickness, capstyle=tk.ROUND, smooth=True)
            self.current_items.append(item)
            self.start_x = event.x
            self.start_y = event.y
        elif self.current_tool == "line":
            if self.current_items:
                self.canvas.coords(self.current_items[0], self.start_x, self.start_y, event.x, event.y)
        elif self.current_tool == "parallel":
            if len(self.current_items) == 2:
                offset = 40
                self.canvas.coords(self.current_items[0], self.start_x, self.start_y, event.x, event.y)
                self.canvas.coords(self.current_items[1], self.start_x, self.start_y + offset, event.x, event.y + offset)
        elif self.current_tool == "bounce":
            if len(self.current_items) == 2:
                self.canvas.coords(self.current_items[0], self.start_x, self.start_y, event.x, event.y)
                mirror_x = self.start_x - (event.x - self.start_x)
                self.canvas.coords(self.current_items[1], self.start_x, self.start_y, mirror_x, event.y)

    def on_button_release(self, event):
        if not self.is_drawing_mode: return
        if self.current_items:
            self.history.append(self.current_items)
            self.current_items = []

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = SuperPen()
    app.run()
