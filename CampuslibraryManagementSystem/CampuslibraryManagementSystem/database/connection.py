import psycopg2


def connect_db():
    try:
        print("Starting...")
        connection = psycopg2.connect(
            host="localhost",
            database="campus_library_db",
            user="postgres",
            password="YOUR_ACTUAL_POSTGRES_PASSWARD"
                     "",
            port="5432",
            connect_timeout=5,
        )
        print("Database connected successfully!")
        return connection
    except Exception as e:
        print("Database connection failed:", e)
        return None


if __name__ == "__main__":
    conn = connect_db()
    if conn:
        conn.close()