
import re
import sqlite3
import requests
import pandas as pd

API_URL = "http://127.0.0.1:8001/comments"

DB_PATH = "comments_chunks.db"

def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def chunk_words(text: str, chunk_size: int = 30) -> list[str]:
    words = text.split()
    return [" ".join(words[i : i + chunk_size]) for i in range(0, len(words), chunk_size)]

def main():
    resp = requests.get(API_URL, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    df = pd.DataFrame(data)
    df["email"] = df["email"].astype(str)
    df["body"] = df["body"].astype(str)

    df = df[df["email"].str.endswith(".org", na=False)]
    df = df[df["body"].str.split().str.len() > 20]

    df["clean_body"] = df["body"].apply(clean_text)

    rows_to_insert = []
    for _, row in df.iterrows():
        comment_id = int(row["id"])
        for chunk in chunk_words(row["clean_body"], 30):
            if chunk.strip():
                rows_to_insert.append((comment_id, chunk))

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            comment_id INTEGER NOT NULL,
            chunk_text TEXT NOT NULL
        )
        """
    )
    conn.commit()

    cur.executemany(
        "INSERT INTO chunks (comment_id, chunk_text) VALUES (?, ?)",
        rows_to_insert,
    )
    conn.commit()

    cur.execute(
        """
        SELECT comment_id, chunk_text
        FROM chunks
        WHERE lower(chunk_text) LIKE ?
        """,
        ("%python%",),
    )
    results = cur.fetchall()

    for comment_id, chunk_text in results:
        print(chunk_text)
        print(comment_id)

    conn.close()

if __name__ == "__main__":
    main()
