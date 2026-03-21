import hashlib
import sqlite3
import os
import bcrypt

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "db", "database.db")


def md5(password: str) -> str:
    return hashlib.md5(password.encode()).hexdigest()

def bc(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

USERS = [
    ("test", "supersecrepassword", "Test user", 0, "dummy.webp"),
    ("admin", "veryhardpassword", "Admin", 1, "dummy.webp"),
    ("michael", "amanda", "Retired... sort of.", 0, "michael.jpg"),
    ("trevor", "iloveflying123", "Chaos is a lifestyle.", 0, "trevor.webp"),
    ("franklin", "tonya21", "Trying to go legit.", 0, "franklin.png"),
    ("lester", "xxx111222333", "Information is power.", 0, "lester.png"),
    ("amanda", "amanda", "Living my best life.", 0, "amanda.jpg"),
]

POSTS = [
    ("michael", "Just moved back to Los Santos. What could go wrong?"),
    ("lester", "Check out my [cool cat](http://localhost:9000)!"),
    ("trevor", "Anyone seen my plane?"),
    ("franklin", "Big moves coming soon. Stay tuned."),
    ("lester", "Remember: trust no one."),
    ("amanda", "Yoga fixes everything."),
    ("trevor", "Why is everyone so annoying???"),
    ("michael", "Family therapy again..."),
    ("franklin", "New business opportunity 👀"),
    ("lester", "Data breach? Not my problem."),
    ("trevor", '<script>alert("xss")</script>'),
]


def seed(db_path: str = DB_PATH):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    print("CLEARING existing data")
    # cur.execute("DELETE FROM logs")
    cur.execute("DELETE FROM posts")
    cur.execute("DELETE FROM users")
    cur.execute("DELETE FROM sqlite_sequence WHERE name IN ('users', 'posts')")

    print("INSERTING users")
    user_ids = {}
    for username, password, bio, is_admin, profile_pic in USERS:
        cur.execute(
            "INSERT INTO users (username, password_hash, bio, is_admin, profile_pic) VALUES (?, ?, ?, ?, ?)",
            (username, bc(password), bio, is_admin, profile_pic),
        )
        user_ids[username] = cur.lastrowid
        print(f"{username} -> {bc(password)} (pwd: {password})")

    print("INSERTING POSTS")
    for username, content in POSTS:
        cur.execute(
            "INSERT INTO posts (user_id, content) VALUES (?, ?)",
            (user_ids[username], content),
        )

    conn.commit()
    conn.close()
    print("DONE!")


if __name__ == "__main__":
    seed()