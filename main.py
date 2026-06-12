"""
main.py
Entry point for OBS Recording Renamer.
Run: python main.py
"""

from gui import RenamerApp


def main():
    app = RenamerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
