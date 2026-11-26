
import pymysql

# 1. 连接 MySQL
conn = pymysql.connect(
    host="127.0.0.1",
    port=3306,
    user="root",
    password="20020407",
    charset="utf8mb4"
)

print("MySQL 连接成功！")

# 2. 创建游标
cursor = conn.cursor()

# 3. 创建数据库（如果不存在）
cursor.execute("CREATE DATABASE IF NOT EXISTS student_db")

# 4. 选择数据库
cursor.execute("USE student_db")

# 5. 创建学生表（如果不存在）
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    age INT,
    score FLOAT
)
""")

print("学生表准备完成！")

# 6. 添加学生
sql = """
INSERT INTO students (name, age, score)
VALUES (%s, %s, %s)
"""

cursor.execute(sql, ("张三", 20, 88.5))

# 7. 提交事务，保存数据
conn.commit()

print("学生添加成功！")

# 8. 查询所有学生
cursor.execute("SELECT * FROM students")

students = cursor.fetchall()

print("所有学生信息：")

for student in students:
    print(student)

# 9. 关闭游标和连接
cursor.close()
conn.close()

print("数据库连接已关闭！")

