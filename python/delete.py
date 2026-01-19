import mysql.connector

# Connect to MySQL
conn = mysql.connector.connect(
    host="localhost",        # change if your MySQL is on another host
    user="root",             # your MySQL username
    password="5216",# your MySQL password
    database="voting_system" # your database name
)

cursor = conn.cursor()

try:
    # Delete all records from both tables
    cursor.execute("DELETE FROM blockchain_votes;")
    cursor.execute("DELETE FROM candidates;")
    
    # Commit the changes to the database
    conn.commit()
    print("✅ All data deleted successfully from both tables.")

except mysql.connector.Error as err:
    print("❌ Error:", err)
    conn.rollback()  # Undo if any error occurs

finally:
    cursor.close()
    conn.close()
