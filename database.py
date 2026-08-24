import  sqlite3 
import os 

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database_bibloteca.db")

def get_db():
    conexion = sqlite3.connect(DB_PATH)
    cursor = conexion.cursor()
    try:
        yield conexion, cursor
    finally:
        conexion.close()