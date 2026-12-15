# Лабораторна робота №2. Основи MySQL, варіант 3.
import getpass
import os
import mysql.connector
from mysql.connector import Error

HOST = os.getenv("MYSQL_HOST", "localhost")
ADMIN_USER = os.getenv("MYSQL_ADMIN_USER", "root")
DATABASE = "lab02_store"
TABLE = "products"
LAB_USER = "bulyzhnikov"
LAB_USER_HOST = os.getenv("MYSQL_USER_HOST", "localhost")


def prepare_database(admin_password, student_password):
    connection = mysql.connector.connect(
        host=HOST, user=ADMIN_USER, password=admin_password
    )
    try:
        cursor = connection.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DATABASE}")
        cursor.execute(
            f"CREATE TABLE IF NOT EXISTS {DATABASE}.{TABLE} ("
            "id INT PRIMARY KEY, name VARCHAR(50), quantity INT)"
        )
        cursor.executemany(
            f"INSERT IGNORE INTO {DATABASE}.{TABLE} "
            "(id, name, quantity) VALUES (%s, %s, %s)",
            [(1, "Зошит", 12), (2, "Ручка", 25), (3, "Папка", 8)],
        )
        cursor.execute(
            f"CREATE USER IF NOT EXISTS '{LAB_USER}'@'{LAB_USER_HOST}' "
            "IDENTIFIED BY %s",
            (student_password,),
        )
        cursor.execute(
            f"ALTER USER '{LAB_USER}'@'{LAB_USER_HOST}' IDENTIFIED BY %s",
            (student_password,),
        )
        cursor.execute(
            "GRANT SELECT, INSERT, UPDATE, DELETE "
            f"ON {DATABASE}.{TABLE} TO '{LAB_USER}'@'{LAB_USER_HOST}'"
        )
        connection.commit()
        print("Користувач bulyzhnikov готовий.")
        print("Права надано тільки для lab02_store.products.")
    finally:
        cursor.close()
        connection.close()


def delete_selected_record(student_password):
    connection = mysql.connector.connect(
        host=HOST,
        user=LAB_USER,
        password=student_password,
        database=DATABASE,
    )
    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM products WHERE id = %s", (2,))
        connection.commit()
        print(f"Видалено записів: {cursor.rowcount}")

        cursor.execute(
            "SELECT id, name, quantity FROM products ORDER BY id"
        )
        print("Залишилися товари:")
        for row in cursor.fetchall():
            print(row)
    finally:
        cursor.close()
        connection.close()


def main():
    admin_password = getpass.getpass("Пароль адміністратора MySQL: ")
    student_password = getpass.getpass(
        "Пароль нового користувача bulyzhnikov: "
    )
    try:
        prepare_database(admin_password, student_password)
        delete_selected_record(student_password)
    except Error as error:
        print(f"Помилка MySQL: {error}")


if __name__ == "__main__":
    main()
