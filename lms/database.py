import os
import mysql.connector


def get_connection():
    return mysql.connector.connect(
        host=os.environ["MYSQL_HOST"],
        port=int(os.environ["MYSQL_PORT"]),
        user=os.environ["MYSQL_USER"],
        password=os.environ["MYSQL_PASSWORD"],
        database=os.environ["LMS_DB"]
    )


if __name__ == "__main__":
    conn = get_connection()
    print("Ket noi MySQL LMS thanh cong!")
    conn.close()