import mysql.connector
from mysql.connector import Error

def create_database_connection():
    """Create database connection"""
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',  # Change to your MySQL username
            password='5216',  # Change to your MySQL password
            database='voting_system'
        )
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def setup_database():
    """Create database and tables"""
    try:
        # Connect without specifying database first
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='5216'
        )
        cursor = connection.cursor()
        
        # Create database
        cursor.execute("CREATE DATABASE IF NOT EXISTS voting_system")
        cursor.execute("USE voting_system")
        
        # Create candidates table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS candidates (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL UNIQUE,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create voters table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS voters (
                id INT AUTO_INCREMENT PRIMARY KEY,
                voter_id VARCHAR(50) NOT NULL UNIQUE,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255),
                phone VARCHAR(15),
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create blockchain_votes table for tracking
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS blockchain_votes (
                id INT AUTO_INCREMENT PRIMARY KEY,
                voter_id VARCHAR(50) NOT NULL,
                candidate_id INT NOT NULL,
                transaction_hash VARCHAR(255),
                block_number INT,
                voted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (candidate_id) REFERENCES candidates(id),
                FOREIGN KEY (voter_id) REFERENCES voters(voter_id)
            )
        """)
        
        # Insert sample data
        cursor.execute("""
            INSERT IGNORE INTO candidates (name, description) VALUES 
            ('Alice Johnson', 'Experienced leader with focus on education'),
            ('Bob Smith', 'Economic development specialist'),
            ('Carol Davis', 'Environmental advocate')
        """)
        
        cursor.execute("""
            INSERT IGNORE INTO voters (voter_id, name, email, phone) VALUES 
            ('V001', 'John Doe', 'john@email.com', '1234567890'),
            ('V002', 'Jane Smith', 'jane@email.com', '1234567891'),
            ('V003', 'Mike Johnson', 'mike@email.com', '1234567892'),
            ('V004', 'Sarah Wilson', 'sarah@email.com', '1234567893')
        """)
        
        connection.commit()
        print("✅ Database setup completed successfully!")
        
    except Error as e:
        print(f"❌ Error setting up database: {e}")
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

if __name__ == "__main__":
    setup_database()
