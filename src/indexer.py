

import sqlite3

DB_NAME = 'research_index.db'

def initialize_database():
    """
    Creates the database and tables for both PDF documents and videos.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Table for PDF image search
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY,
            document_path TEXT,
            page_number INTEGER,
            image_path TEXT,
            extracted_text TEXT,
            ocr_data TEXT
        )
    ''')
    
    # New table for video search
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS videos (
            id INTEGER PRIMARY KEY,
            video_path TEXT,
            word TEXT,
            start_time REAL,
            end_time REAL
        )
    ''')
    
    conn.commit()
    conn.close()

def add_to_index(extracted_data):
    """
    Adds a list of extracted PDF image data to the 'documents' table.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    for item in extracted_data:
        cursor.execute('''
            INSERT INTO documents (document_path, page_number, image_path, extracted_text, ocr_data)
            VALUES (?, ?, ?, ?, ?)
        ''', (item['document_path'], item['page_number'], item['image_path'], item['extracted_text'], item['ocr_data']))
    conn.commit()
    conn.close()
    print(f"[+] Indexed {len(extracted_data)} items from PDF.")

def add_video_to_index(extracted_video_data):
    """
    Adds a list of extracted video data to the 'videos' table.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    for item in extracted_video_data:
        cursor.execute('''
            INSERT INTO videos (video_path, word, start_time, end_time)
            VALUES (?, ?, ?, ?)
        ''', (item['video_path'], item['word'], item['start_time'], item['end_time']))
    conn.commit()
    conn.close()
    print(f"[+] Indexed {len(extracted_video_data)} words from video.")

