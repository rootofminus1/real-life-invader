from fastapi import Request
from .db import get_log_db


def log_action(user_id, action, details, request: Request):
    db = get_log_db()
    ip = request.client.host if request.client else "unknown"

    # technically no sqli? but still breakable somehow?
    safe_action  = str(action).replace("'", "''")
    safe_details = str(details).replace("'", "''")
    safe_ip      = str(ip).replace("'", "''")

    query = f"""
        INSERT INTO logs (user_id, action, details, ip)
        VALUES ({user_id if user_id else 'NULL'}, '{safe_action}', '{safe_details}', '{safe_ip}')
    """

    db.execute(query)
    db.commit()