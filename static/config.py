import mysql.connector

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",          
        password="Bobby",  
        database="banking_db"
    )
    return connection
