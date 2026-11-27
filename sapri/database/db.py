
import sqlite3
from pathlib import Path
from datetime import datetime, timezone


# =====================================
# DATABASE CONFIGURATION
# =====================================

ROOT_DIR = Path(__file__).resolve().parents[2]

DATABASE_DIR = ROOT_DIR / "workspace"
DATABASE_PATH = DATABASE_DIR / "sapri.db"


def get_connection():

    DATABASE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# =====================================
# DATABASE INITIALIZATION
# =====================================

def init_db():

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,

                FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
                ON DELETE CASCADE
            )
        """)

        # Add summary column if it does not exist
        columns = connection.execute(
            "PRAGMA table_info(conversations)"
        ).fetchall()

        column_names = [column["name"] for column in columns]

        if "summary" not in column_names:
            connection.execute(
                """
                ALTER TABLE conversations
                ADD COLUMN summary TEXT DEFAULT ''
                """
            )

        # Add summary message tracking column
        columns = connection.execute(
            "PRAGMA table_info(conversations)"
        ).fetchall()

        column_names = [column["name"] for column in columns]

        if "summary_message_id" not in column_names:
            connection.execute(
                """
                ALTER TABLE conversations
                ADD COLUMN summary_message_id INTEGER DEFAULT 0
                """
            )

        connection.commit()


# =====================================
# CONVERSATION MANAGEMENT
# =====================================

def create_conversation(title="New Conversation"):

    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:

        cursor = connection.execute(
            """
            INSERT INTO conversations (title, created_at)
            VALUES (?, ?)
            """,
            (title, now)
        )

        connection.commit()

        return cursor.lastrowid


def add_message(conversation_id, role, content):

    now = datetime.now(timezone.utc).isoformat()

    if role not in ("user", "assistant"):
        raise ValueError("Invalid message role.")

    with get_connection() as connection:

        connection.execute(
            """
            INSERT INTO messages (
                conversation_id,
                role,
                content,
                created_at
            )
            VALUES (?, ?, ?, ?)
            """,
            (conversation_id, role, content, now)
        )

        connection.commit()


# =====================================
# READ CONVERSATION HISTORY
# =====================================


def get_messages(conversation_id):

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT id, role, content, created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
            """,
            (conversation_id,)
        ).fetchall()

        return [dict(row) for row in rows]



def list_conversations():

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT id, title, created_at
            FROM conversations
            ORDER BY id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]


def get_latest_conversation():

    with get_connection() as connection:

        row = connection.execute(
            """
            SELECT
                c.id,
                c.title,
                c.created_at
            FROM conversations c

            ORDER BY
                COALESCE(
                    (
                        SELECT MAX(m.created_at)
                        FROM messages m
                        WHERE m.conversation_id = c.id
                    ),
                    c.created_at
                ) DESC,
                c.id DESC

            LIMIT 1
            """
        ).fetchone()

        return dict(row) if row else None

def get_conversation(conversation_id):

    with get_connection() as connection:

        row = connection.execute(
            """
            SELECT id, title, created_at
            FROM conversations
            WHERE id = ?
            """,
            (conversation_id,)
        ).fetchone()

        return dict(row) if row else None


def rename_conversation(conversation_id, new_title):

    new_title = new_title.strip()

    if not new_title:
        raise ValueError("Conversation title cannot be empty.")

    with get_connection() as connection:

        cursor = connection.execute(
            """
            UPDATE conversations
            SET title = ?
            WHERE id = ?
            """,
            (new_title, conversation_id)
        )

        connection.commit()

        return cursor.rowcount > 0


def delete_conversation(conversation_id):

    with get_connection() as connection:

        cursor = connection.execute(
            """
            DELETE FROM conversations
            WHERE id = ?
            """,
            (conversation_id,)
        )

        connection.commit()

        return cursor.rowcount > 0

def search_conversations(query):

    query = query.strip()

    if not query:
        return []

    search_pattern = f"%{query}%"

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT DISTINCT
                c.id,
                c.title,
                c.created_at

            FROM conversations c

            LEFT JOIN messages m
                ON c.id = m.conversation_id

            WHERE
                c.title LIKE ?
                OR m.content LIKE ?

            ORDER BY
                c.id DESC
            """,
            (search_pattern, search_pattern)
        ).fetchall()

        return [dict(row) for row in rows]

def get_conversation_summary(conversation_id):

    with get_connection() as connection:

        row = connection.execute(
            """
            SELECT summary
            FROM conversations
            WHERE id = ?
            """,
            (conversation_id,)
        ).fetchone()

        return row["summary"] if row else None


def update_conversation_summary(conversation_id, summary):

    with get_connection() as connection:

        cursor = connection.execute(
            """
            UPDATE conversations
            SET summary = ?
            WHERE id = ?
            """,
            (summary, conversation_id)
        )

        connection.commit()

        return cursor.rowcount > 0

def get_summary_state(conversation_id):

    with get_connection() as connection:

        row = connection.execute(
            """
            SELECT summary, summary_message_id
            FROM conversations
            WHERE id = ?
            """,
            (conversation_id,)
        ).fetchone()

        if not row:
            return None

        return {
            "summary": row["summary"] or "",
            "summary_message_id": row["summary_message_id"] or 0,
        }


def update_conversation_summary(
    conversation_id,
    summary,
    last_message_id
):

    with get_connection() as connection:

        cursor = connection.execute(
            """
            UPDATE conversations
            SET summary = ?,
                summary_message_id = ?
            WHERE id = ?
            """,
            (summary, last_message_id, conversation_id)
        )

        connection.commit()

        return cursor.rowcount > 0
