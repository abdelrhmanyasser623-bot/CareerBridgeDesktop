"""CareerBridge Desktop - entry point: connects the GUI to the database."""
from database import Database
from gui import App


def main():
    db = Database()
    app = App(db)
    app.mainloop()
    db.close()


if __name__ == "__main__":
    main()
