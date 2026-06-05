import pymysql
from .config import DB_CONFIG


class Database:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(Database, cls).__new__(cls, *args, **kwargs)
        return cls._instance

    def __init__(self):
        self.connection = None
        self.cursor = None

    def connect(self):
        if not self.connection or not self._is_connection_alive():
            try:
                self.connection = pymysql.connect(
                    host=DB_CONFIG['host'],
                    port=DB_CONFIG['port'],
                    database=DB_CONFIG['database'],
                    user=DB_CONFIG['user'],
                    password=DB_CONFIG['password'],
                    charset=DB_CONFIG['charset'],
                    cursorclass=pymysql.cursors.DictCursor
                )
                self.cursor = self.connection.cursor()
                return True
            except Exception as e:
                print(f"数据库连接失败: {e}")
                return False
        return True

    def _is_connection_alive(self):
        try:
            self.connection.ping(reconnect=True)
            return True
        except Exception:
            return False

    def execute(self, sql, params=None):
        try:
            if not self.connect():
                return None
            self.cursor.execute(sql, params)
            return self.cursor
        except Exception as e:
            print(f"SQL执行失败: {e}")
            print(f"SQL: {sql}")
            print(f"Params: {params}")
            return None

    def query(self, sql, params=None):
        cursor = self.execute(sql, params)
        if cursor:
            return cursor.fetchall()
        return None

    def query_one(self, sql, params=None):
        cursor = self.execute(sql, params)
        if cursor:
            return cursor.fetchone()
        return None

    def insert(self, sql, params=None):
        cursor = self.execute(sql, params)
        if cursor:
            self.connection.commit()
            return self.cursor.lastrowid
        return None

    def update(self, sql, params=None):
        cursor = self.execute(sql, params)
        if cursor:
            self.connection.commit()
            return cursor.rowcount
        return None

    def delete(self, sql, params=None):
        cursor = self.execute(sql, params)
        if cursor:
            self.connection.commit()
            return cursor.rowcount
        return None

    def close(self):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def get_db():
    return Database()
