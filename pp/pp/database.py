# coding=utf-8
import config
import psycopg2
from psycopg2.extras import RealDictCursor
from config import DB_CONFIG

def get_connection():        
    conn = psycopg2.connect(**DB_CONFIG)
    return conn

def execute_query(query, params=None, fetch=False):
    conn = None
    try:
        conn = get_connection()
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, params or ())
            
            if fetch:
                result = cur.fetchall()
            else:
                result = True
                
            conn.commit()  
            return result
    except Exception as e:
        print(f"Ошибка базы данных: {e}")
        if conn:
            conn.rollback()
        return None
    finally:
        if conn:
            conn.close()

