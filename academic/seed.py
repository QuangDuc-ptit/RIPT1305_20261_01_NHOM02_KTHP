"""Insert the 12 demonstration students into local MySQL academic_db; this script is not automatic."""

from datetime import datetime, timezone

from app import get_db


STUDENTS = [
    ("SV001", "Nguyen Van An", "an.updated@uni.edu.vn", "KTPM01", "ACTIVE"),
    ("SV002", "Tran Thi Binh", "binh.tran@uni.edu.vn", "KTPM01", "ACTIVE"),
    ("SV003", "Le Quang Cuong", "cuong.le@uni.edu.vn", "KTPM02", "ACTIVE"),
    ("SV004", "Pham Minh Duc", "duc.pham@uni.edu.vn", "KTPM02", "ACTIVE"),
    ("SV005", "Hoang Thi Dung", "dung.hoang@uni.edu.vn", "HTTT01", "ACTIVE"),
    ("SV006", "Vu Thanh Giang", "giang.vu@uni.edu.vn", "HTTT01", "ACTIVE"),
    ("SV007", "Dang Hoang Hai", "hai.dang@uni.edu.vn", "KTPM03", "ACTIVE"),
    ("SV008", "Bui Ngoc Hanh", "hanh.bui@uni.edu.vn", "KTPM03", "ACTIVE"),
    ("SV009", "Nguyen Thi Thu Huong", "huong.nguyen@uni.edu.vn", "HTTT02", "ACTIVE"),
    ("SV010", "Tran Nguyen Hoang Long", "long.tran@uni.edu.vn", "KTPM01", "ACTIVE"),
    ("SV011", "Le Thi Minh Chau", "chau.le@uni.edu.vn", "HTTT02", "ACTIVE"),
    ("SV012", "Pham Nguyen Thi Thanh Thuy", "thuy.pham@uni.edu.vn", "KTPM02", "ACTIVE"),
]


def seed_students():
    connection = get_db()
    try:
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        with connection.cursor() as cursor:
            cursor.executemany(
                """INSERT INTO students (mssv, full_name, email, `class`, status, updated_at)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                [(*student, now) for student in STUDENTS],
            )
        connection.commit()
        print(f"Inserted {len(STUDENTS)} Academic demonstration students into local MySQL.")
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


if __name__ == "__main__":
    seed_students()
