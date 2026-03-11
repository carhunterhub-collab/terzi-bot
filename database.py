import sqlite3

def init_db():
    conn = sqlite3.connect('terzi_bot.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            telegram_id INTEGER UNIQUE,
            first_name TEXT,
            last_name TEXT,
            username TEXT
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            service TEXT,
            object_type TEXT,
            area REAL,
            deadline TEXT,
            name TEXT,
            phone TEXT,
            address TEXT,
            comment TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    conn.commit()
    conn.close()

def add_user(telegram_id, first_name, last_name, username):
    conn = sqlite3.connect('terzi_bot.db')
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO users (telegram_id, first_name, last_name, username) VALUES (?, ?, ?, ?)",
                   (telegram_id, first_name, last_name, username))
    conn.commit()
    conn.close()

def add_lead(user_id, service, object_type, area, deadline, name, phone, address, comment):
    conn = sqlite3.connect('terzi_bot.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO leads (user_id, service, object_type, area, deadline, name, phone, address, comment) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                   (user_id, service, object_type, area, deadline, name, phone, address, comment))
    conn.commit()
    conn.close()

def get_user_id_by_telegram_id(telegram_id):
    conn = sqlite3.connect('terzi_bot.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE telegram_id = ?", (telegram_id,))
    user_id = cursor.fetchone()
    conn.close()
    return user_id[0] if user_id else None

if __name__ == '__main__':
    init_db()
    print("Database initialized and tables created.")
