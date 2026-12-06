"""Change four Academic emails in local MySQL to demonstrate pre-sync divergence."""

from datetime import datetime, timezone

import pymysql

from app import get_db


# Keep the four student IDs and target emails from the original demo script.
CHANGES = {
    "SV002": "binh.new@uni.edu.vn",
    "SV004": "duc.new@uni.edu.vn",
    "SV006": "giang.new@uni.edu.vn",
    "SV008": "hanh.new@uni.edu.vn",
}


def make_inconsistency():
    connection = get_db()
    try:
        results = []
        with connection.cursor() as cursor:
            for mssv, new_email in CHANGES.items():
                cursor.execute(
                    "SELECT full_name, email FROM students WHERE mssv = %s FOR UPDATE",
                    (mssv,),
                )
                student = cursor.fetchone()
                if student is None:
                    raise ValueError(f"Student {mssv} does not exist; transaction cancelled")

                updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
                cursor.execute(
                    "UPDATE students SET email = %s, updated_at = %s WHERE mssv = %s",
                    (new_email, updated_at, mssv),
                )
                results.append((mssv, student["full_name"], student["email"], new_email))

        connection.commit()
        for mssv, full_name, old_email, new_email in results:
            print(f"{mssv} | {full_name} | {old_email} -> {new_email}")
        print("local MySQL Academic email changes committed.")
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


if __name__ == "__main__":
    try:
        make_inconsistency()
    except pymysql.MySQLError:
        # Do not print connection details that may contain sensitive values.
        print("Could not update Academic records in local MySQL; transaction rolled back.")
        raise SystemExit(1)
