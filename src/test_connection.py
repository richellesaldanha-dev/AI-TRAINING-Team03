
import os
import mysql.connector
from dotenv import load_dotenv

# Load database credentials
load_dotenv()

try:
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    if connection.is_connected():
        print("SUCCESS! Connected to MySQL Server.")

        cursor = connection.cursor()

        cursor.execute("SELECT VERSION()")

        version = cursor.fetchone()

        print("MySQL Version:", version[0])

        cursor.close()
        connection.close()

except mysql.connector.Error as error:
    print("MySQL Connection Failed:", error)
