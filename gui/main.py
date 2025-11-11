from backend import SQLiteDataStore
from gui.app import StudyPlannerApp

def main():
    ds = SQLiteDataStore()
    app = StudyPlannerApp(datastore=ds)
    app.mainloop()

if __name__ == "__main__":
    main()