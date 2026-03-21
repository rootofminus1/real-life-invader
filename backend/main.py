from fastapi import FastAPI, Request, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from .db import get_db, get_log_db
from .logging import log_action
import hashlib
import shutil
import os
import bcrypt

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)



def get_current_user(request: Request):
    user_id = request.cookies.get("user_id")
    if not user_id:
        return None
    db = get_db()
    query = f"SELECT * FROM users WHERE id = {user_id}"
    return db.execute(query).fetchone()



@app.post("/login")
async def login(request: Request):
    data = await request.json()
    db = get_db()

    username = data.get("username")
    password = data.get("password")

    cursor = db.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()

    if not user or not bcrypt.checkpw(password.encode(), user["password_hash"].encode()):
        return {"error": "invalid credentials"}

    log_action(user["id"], "login", f"username={username}", request)

    response = JSONResponse(dict(user))
    response.set_cookie(
        key="user_id", 
        value=str(user["id"]),
        samesite="strict"
    )
    return response


@app.post("/logout")
async def logout(request: Request):
    user = get_current_user(request)
    if user:
        log_action(user["id"], "logout", f"username={user['username']}", request)
    response = JSONResponse({"status": "ok"})
    response.delete_cookie("user_id")
    return response


@app.post("/users/me/delete")
async def delete_me(request: Request):
    origin = request.headers.get("origin")
    if origin != "http://localhost:5173":
        return {"error": "invalid origin"}

    user = get_current_user(request)
    if not user:
        return {"error": "not logged in"}

    db = get_db()

    log_action(user["id"], "delete_account", f"username={user['username']}", request)

    db.execute(f"DELETE FROM posts WHERE user_id = {user['id']}")
    db.execute(f"DELETE FROM users WHERE id = {user['id']}")
    db.commit()

    response = JSONResponse({"status": "deleted"})
    response.delete_cookie("user_id")
    return response


@app.post("/register")
async def register(request: Request):
    data = await request.json()
    db = get_db()

    username = data.get("username")
    password = data.get("password")

    # password_hash = hashlib.md5(password.encode()).hexdigest()
    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    query = f"""
        INSERT INTO users (username, password_hash)
        VALUES ('{username}', '{password_hash}')
    """
    db.execute(query)
    db.commit()

    log_action(None, "register", f"username={username}", request)
    return {"status": "created"}


@app.get("/users/me")
def me(request: Request):
    user = get_current_user(request)
    if not user:
        return {"error": "not logged in"}
    return dict(user)


@app.post("/users/me/edit")
async def edit_me(request: Request):
    user = get_current_user(request)
    if not user:
        return {"error": "not logged in"}

    data = await request.json()
    db = get_db()

    bio        = data.get("bio", "").replace("'", "''")
    custom_css = data.get("custom_css", "").replace("'", "''")
    profile_pic = data.get("profile_pic", "").replace("'", "''")

    query = f"""
        UPDATE users
        SET bio = '{bio}',
            custom_css = '{custom_css}',
            profile_pic = '{profile_pic}'
        WHERE id = {user["id"]}
    """
    db.execute(query)
    db.commit()

    log_action(user["id"], "edit_profile", str(data), request)
    return {"status": "ok"}



@app.get("/users/{user_id}")
def get_user(user_id: str, request: Request):
    user = get_current_user(request)
    user_id_to_log = None
    if user:
        user_id_to_log = user["id"]

    # db = get_db()
    # cursor = db.cursor()
    # cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))  
    # row = cursor.fetchone()
    db = get_db()
    query = f"SELECT * FROM users WHERE id = {user_id}"
    row = db.execute(query).fetchone()

    log_action(user_id_to_log, "view_user", f"user_id={user_id}", request)

    if not row:
        return {"error": "user not found"}
    return dict(row)


@app.post("/users/{user_id}/edit")
async def edit_user(user_id: str, request: Request):
    current_user = get_current_user(request)
    if not current_user:
        return {"error": "not logged in"}

    if current_user["id"] != int(user_id) and not current_user["is_admin"]:
        return {"error": "unauthorized"}

    data = await request.json()
    db = get_db()

    bio = data.get("bio", "").replace("'", "''")
    custom_css = data.get("custom_css", "").replace("'", "''")
    profile_pic = data.get("profile_pic", "").replace("'", "''")

    query = f"""
        UPDATE users
        SET bio = '{bio}',
            custom_css = '{custom_css}',
            profile_pic = '{profile_pic}'
        WHERE id = {user_id}
    """
    db.execute(query)
    db.commit()

    log_action(user_id, "edit_profile", str(data), request)
    return {"status": "ok"}



@app.get("/posts")
def get_posts():
    db = get_db()
    rows = db.execute("""
        SELECT
            posts.id,
            posts.content,
            posts.created_at,
            users.id as user_id,
            users.username,
            users.profile_pic
        FROM posts
        JOIN users ON posts.user_id = users.id
        ORDER BY posts.created_at DESC
    """).fetchall()
    return [dict(r) for r in rows]


@app.post("/posts")
async def create_post(request: Request):
    user = get_current_user(request)
    if not user:
        return {"error": "not logged in"}

    data = await request.json()
    content = data.get("content", "")
    db = get_db()

    safe_content = content.replace("'", "''")

    query = f"""
        INSERT INTO posts (user_id, content)
        VALUES ({user['id']}, '{safe_content}')
    """
    db.execute(query)
    db.commit()

    log_action(user["id"], "create_post", f"content={content[:50]}", request)
    return {"status": "created"}


@app.get("/logs")
def get_logs(request: Request):
    current_user = get_current_user(request)
    if not current_user:
        return {"error": "not logged in"}

    if not current_user["is_admin"]:
        return {"error": "unauthorized"}

    db = get_log_db()
    rows = db.execute(
        "SELECT * FROM logs ORDER BY created_at DESC LIMIT 200"
    ).fetchall()
    return [dict(r) for r in rows]



@app.post("/upload")
async def upload(request: Request, file: UploadFile = File(...)):
    file_path = f"{UPLOAD_DIR}/{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    log_action(None, "upload", f"filename={file.filename}", request)
    return {"filename": file.filename}


@app.get("/uploads/{filename}")
def get_file(filename: str):
    # TODO: make this actually path-traversable (somehow it isnt)
    path = f"{UPLOAD_DIR}/{filename}"
    return FileResponse(path)


@app.get("/users")
def get_users(request: Request):
    db = get_db()
    rows = db.execute(
        "SELECT id, username, profile_pic, is_admin FROM users ORDER BY id"
    ).fetchall()
    return [dict(r) for r in rows]


@app.delete("/logs")
def delete_logs(request: Request):
    current_user = get_current_user(request)
    if not current_user:
        return {"error": "not logged in"}

    if not current_user["is_admin"]:
        return {"error": "unauthorized"}

    db = get_log_db()
    db.execute("DELETE FROM logs")
    db.execute("DELETE FROM sqlite_sequence WHERE name = 'logs'")
    db.commit()
    return {"status": "cleared"}