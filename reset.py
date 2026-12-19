import sqlite3
from pathlib import Path

path = Path(__file__).resolve().with_name("demo.sqlite")
if (
    path.is_file()
    and not path.is_symlink()
    and input("Delete all local demo cases? Type RESET to confirm: ") == "RESET"
):
    with sqlite3.connect(path) as con:
        con.execute("PRAGMA foreign_keys=ON")
        con.execute("DELETE FROM sessions")
    print("Demo cases removed.")
else:
    print("No changes.")
