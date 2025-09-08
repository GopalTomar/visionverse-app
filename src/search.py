

import sqlite3

DB_NAME = 'research_index.db'

def search_keyword(keyword):
    """
    Searches for a keyword in the PDF image index and returns all relevant data.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT document_path, page_number, image_path, extracted_text, ocr_data FROM documents WHERE extracted_text LIKE ?", ('%' + keyword + '%',))
    results = cursor.fetchall()
    conn.close()
    return results

def search_keyword_in_videos(keyword):
    """
    Searches for a keyword in the video index and returns the video path and timestamp.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # Using LOWER() for case-insensitive search
    cursor.execute("SELECT video_path, start_time FROM videos WHERE LOWER(word) LIKE LOWER(?)", ('%' + keyword + '%',))
    results = cursor.fetchall()
    conn.close()
    return results

