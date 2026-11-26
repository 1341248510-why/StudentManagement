from database import get_connection
from password_utils import hash_password
from password_utils import verify_password
import pymysql

def register_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()

    # 1. 检查用户名是否已经存在
    cursor.execute(
        "SELECT id FROM users WHERE username = %s",
        (username,)
    )

    user = cursor.fetchone()

    if user:
        cursor.close()
        conn.close()
        return False

    # 2. 对密码进行哈希
    hashed_password = hash_password(password)

    # 3. 将用户信息写入数据库
    cursor.execute(
        "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
        (username, hashed_password)
    )

    # 4. 提交事务
    conn.commit()

    cursor.close()
    conn.close()

    return True

def login_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT password_hash, role FROM users WHERE username = %s",
        (username,)
    )

    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if not user:
        return None

    hashed_password = user[0]
    role = user[1]

    if verify_password(password, hashed_password):
        return {
            "username": username,
            "role": role
        }

    return None