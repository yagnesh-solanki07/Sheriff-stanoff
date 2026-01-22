import psycopg2
from psycopg2.extras import execute_batch
import json

conn = psycopg2.connect(
    dbname="slot_sim",
    user="postgres",
    password="xxxx", #add your password of postgres user    
    host="localhost",
    port="5432"
)

conn.autocommit = False
cur = conn.cursor()

BUFFER = []
BATCH_SIZE = 50000   # key for speed

def save_spin(
    spin_no,
    is_free_spin,
    grid,
    scatter_count,
    scatter_win,
    line_win,
    total_win,
    rtp
):
    BUFFER.append((
        spin_no,
        is_free_spin,
        json.dumps(grid),              # pass Python list directly
        scatter_count,
        scatter_win,
        line_win,
        total_win,
        rtp
    ))

    if len(BUFFER) >= BATCH_SIZE:
        flush()

def flush():
    global BUFFER
    if not BUFFER:
        return

    execute_batch(
        cur,
        """
        INSERT INTO spins
        (spin_no, is_free_spin, grid,
        scatter_count, scatter_win,
        line_win, total_win, rtp)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        """,
        BUFFER,
        page_size=BATCH_SIZE
    )
    conn.commit()
    BUFFER.clear()

def close():
    flush()
    cur.close()
    conn.close()
