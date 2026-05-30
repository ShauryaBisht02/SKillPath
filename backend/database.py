import mysql.connector
from mysql.connector.pooling import MySQLConnectionPool
from contextlib import contextmanager
import os
from dotenv import load_dotenv

load_dotenv()

_pool = MySQLConnectionPool(
    pool_name="skillpath_pool",
    pool_size=5,
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", 3306)),
    database=os.getenv("DB_NAME", "skillpath_db"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    autocommit=False,
    charset="utf8mb4",
    collation="utf8mb4_unicode_ci",
)


@contextmanager
def get_db():
    """Yield (conn, cursor). Auto-commit on success, rollback on error."""
    conn = _pool.get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        yield conn, cursor
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def init_db():
    """Create tables if they don't exist."""
    with get_db() as (conn, cursor):
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS roadmaps (
                id              INT AUTO_INCREMENT PRIMARY KEY,
                slug            VARCHAR(255) UNIQUE NOT NULL,
                goal            VARCHAR(500) NOT NULL,
                current_role    VARCHAR(255),
                current_skills  TEXT,
                timeframe       VARCHAR(100),
                focus_area      TEXT,
                roadmap_data    JSON NOT NULL,
                created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_slug (slug),
                INDEX idx_created_at (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS roadmap_views (
                id              INT AUTO_INCREMENT PRIMARY KEY,
                roadmap_id      INT NOT NULL,
                viewed_at       DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (roadmap_id) REFERENCES roadmaps(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """)
    print("✅ DB tables ready.")
