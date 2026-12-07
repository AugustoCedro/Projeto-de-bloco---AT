import sqlite3
from unittest import result

def add_many_to_db(connection, batch):
    
    cursor = connection.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sentinela_table (
            record TEXT PRIMARY KEY 
        )
    ''')
    
    cursor.executemany('INSERT INTO sentinela_table (record) VALUES (?)', [(record,) for record in batch])
    
    connection.commit()


def check_record_in_db(connection, record):
    cursor = connection.cursor()
    
    cursor.execute("SELECT * FROM sentinela_table WHERE record = ?", (record,))
    result = cursor.fetchone()

    if result:
        return "ENCONTRADO"
    else:
        return "NAO_ENCONTRADO"