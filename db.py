import sqlite3


class Database:
    def __init__(self, db_file):
        self.connection = sqlite3.connect(db_file, check_same_thread=False)
        self.cursor = self.connection.cursor()
        with self.connection:
            self.cursor.execute(
                """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            reminder_index INTEGER DEFAULT 0,
            count INTEGER DEFAULT 0
        )
    """
            )

    def user_exists(self, user_id):
        with self.connection:
            result = self.cursor.execute(
                "SELECT * from `users` WHERE `user_id`= ?", (user_id,)
            ).fetchmany(1)
            return bool(len(result))

    def add_user(self, user_id):
        with self.connection:
            return self.cursor.execute(
                "INSERT INTO `users` (`user_id`, `reminder_index`) VALUES (?,0)",
                (user_id,),
            )

    def delete_user(self, user_id):
        with self.connection:
            return self.cursor.execute(
                "DELETE FROM users WHERE user_id = ?", (user_id,)
            )

    def get_reminder_index(self, user_id):
        with self.connection:
            row = self.cursor.execute(
                "SELECT `reminder_index` FROM `users` WHERE `user_id`=?",
                (user_id,),
            ).fetchmany(1)
            if not row:
                return
            reminder_index = row[0][0]
            return reminder_index

    def update_reminder_index(self, user_id):
        with self.connection:
            reminder_index = self.get_reminder_index(user_id)
            if reminder_index is None:
                return
            next_index = (reminder_index + 1) % 5
            self.cursor.execute(
                "UPDATE users SET reminder_index = ? WHERE user_id = ?",
                (next_index, user_id),
            )

    def update_count(self, user_id):
        with self.connection:
            count = self.get_count(user_id)
            if count is None:
                return
            next_count = count + 1
            self.cursor.execute(
                "UPDATE users SET count = ? WHERE user_id = ?",
                (next_count, user_id),
            )

    def get_count(self, user_id):
        with self.connection:
            row = self.cursor.execute(
                "SELECT `count` FROM `users` WHERE `user_id`=?",
                (user_id,),
            ).fetchmany(1)
            if not row:
                return
            count = row[0][0]
            return count
