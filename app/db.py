import os
import pymssql
from contextlib import contextmanager
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "1433"))
DB_USER = os.getenv("DB_USER", "sa")
DB_PASSWORD = os.getenv("DB_PASSWORD", "Password123")
DB_NAME = os.getenv("DB_NAME", "master")

def _connect():
    return pymssql.connect(server=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASSWORD, database=DB_NAME, timeout=15)

@contextmanager
def get_cursor(commit: bool = False):
    conn = _connect()
    try:
        cursor = conn.cursor(as_dict=True)
        yield cursor
        if commit:
            conn.commit()
    finally:
        conn.close()
