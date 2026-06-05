from .database import get_db


class StockDailyQuote:
    TABLE_NAME = 'stock_daily_quote'
    RESERVED_WORDS = {'change', 'close', 'open', 'high', 'low'}

    def __init__(self):
        self.db = get_db()

    def _escape_column(self, column):
        if column in self.RESERVED_WORDS:
            return f"`{column}`"
        return column

    def insert(self, data):
        keys = ', '.join([self._escape_column(k) for k in data.keys()])
        placeholders = ', '.join(['%s'] * len(data))
        sql = f"INSERT INTO {self.TABLE_NAME} ({keys}) VALUES ({placeholders})"
        values = tuple(data.values())
        return self.db.insert(sql, values)

    def batch_insert(self, data_list):
        if not data_list:
            return 0
        
        keys = ', '.join([self._escape_column(k) for k in data_list[0].keys()])
        placeholders = ', '.join(['%s'] * len(data_list[0]))
        sql = f"INSERT INTO {self.TABLE_NAME} ({keys}) VALUES ({placeholders})"
        
        values_list = [tuple(item.values()) for item in data_list]
        try:
            if not self.db.connect():
                return 0
            self.db.cursor.executemany(sql, values_list)
            self.db.connection.commit()
            return len(data_list)
        except Exception as e:
            print(f"批量插入失败: {e}")
            return 0

    def get_by_id(self, id):
        sql = f"SELECT * FROM {self.TABLE_NAME} WHERE id = %s"
        return self.db.query_one(sql, (id,))

    def get_by_code_date(self, code, trade_date):
        sql = f"SELECT * FROM {self.TABLE_NAME} WHERE code = %s AND trade_date = %s"
        return self.db.query_one(sql, (code, trade_date))

    def get_by_code(self, code, limit=None):
        sql = f"SELECT * FROM {self.TABLE_NAME} WHERE code = %s ORDER BY trade_date DESC"
        if limit:
            sql += f" LIMIT {limit}"
        return self.db.query(sql, (code,))

    def get_by_date_range(self, start_date, end_date):
        sql = f"SELECT * FROM {self.TABLE_NAME} WHERE trade_date BETWEEN %s AND %s ORDER BY trade_date DESC"
        return self.db.query(sql, (start_date, end_date))

    def get_all(self, limit=None):
        sql = f"SELECT * FROM {self.TABLE_NAME} ORDER BY trade_date DESC"
        if limit:
            sql += f" LIMIT {limit}"
        return self.db.query(sql)

    def update(self, id, data):
        set_clause = ', '.join([f"{self._escape_column(k)} = %s" for k in data.keys()])
        sql = f"UPDATE {self.TABLE_NAME} SET {set_clause} WHERE id = %s"
        values = tuple(list(data.values()) + [id])
        return self.db.update(sql, values)

    def update_by_code_date(self, code, trade_date, data):
        set_clause = ', '.join([f"{self._escape_column(k)} = %s" for k in data.keys()])
        sql = f"UPDATE {self.TABLE_NAME} SET {set_clause} WHERE code = %s AND trade_date = %s"
        values = tuple(list(data.values()) + [code, trade_date])
        return self.db.update(sql, values)

    def delete_by_id(self, id):
        sql = f"DELETE FROM {self.TABLE_NAME} WHERE id = %s"
        return self.db.delete(sql, (id,))

    def delete_by_code_date(self, code, trade_date):
        sql = f"DELETE FROM {self.TABLE_NAME} WHERE code = %s AND trade_date = %s"
        return self.db.delete(sql, (code, trade_date))

    def delete_by_code(self, code):
        sql = f"DELETE FROM {self.TABLE_NAME} WHERE code = %s"
        return self.db.delete(sql, (code,))

    def count(self, code=None):
        if code:
            sql = f"SELECT COUNT(*) as count FROM {self.TABLE_NAME} WHERE code = %s"
            result = self.db.query_one(sql, (code,))
        else:
            sql = f"SELECT COUNT(*) as count FROM {self.TABLE_NAME}"
            result = self.db.query_one(sql)
        return result['count'] if result else 0

    def exists(self, code, trade_date):
        sql = f"SELECT 1 FROM {self.TABLE_NAME} WHERE code = %s AND trade_date = %s"
        result = self.db.query_one(sql, (code, trade_date))
        return result is not None
