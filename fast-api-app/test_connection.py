from database import get_connection

conn = get_connection()

print("数据库连接成功！")

conn.close()