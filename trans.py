"""简谱转调器 - 主入口"""

import tkinter as tk
from gui import AppGUI


def main():
    root = tk.Tk()
    AppGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
