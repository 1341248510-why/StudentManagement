from database import get_connection



def get_all_students(page, page_size, min_score=None, order=None):
    conn = get_connection()
    cursor = conn.cursor()

    offset = (page - 1) * page_size

    # 先准备 SQL 和参数
    sql = "SELECT * FROM students"
    params = []

    # 成绩筛选
    if min_score is not None:
        sql += " WHERE score >= %s"
        params.append(min_score)

    # 排序
    if order == "asc":
        sql += " ORDER BY score ASC"
    elif order == "desc":
        sql += " ORDER BY score DESC"

    # 分页
    sql += " LIMIT %s OFFSET %s"
    params.extend([page_size, offset])

    cursor.execute(sql, params)

    students = cursor.fetchall()

    cursor.close()
    conn.close()

    return students

def add_student(name, age, score):
    conn = get_connection()
    cursor = conn.cursor()

    sql = "INSERT INTO students (name, age, score) VALUES (%s, %s, %s)"
    cursor.execute(sql, (name, age, score))

    conn.commit()

    cursor.close()
    conn.close()


def get_student_by_id(student_id):
    conn = get_connection()
    cursor = conn.cursor()

    sql = "SELECT * FROM students WHERE id = %s"
    cursor.execute(sql, (student_id,))

    student = cursor.fetchone()

    cursor.close()
    conn.close()

    return student

# 修改学生
def update_student(student_id, data):
    conn = get_connection()
    cursor = conn.cursor()

    fields = []
    values = []

    for key, value in data.items():
        if key not in ("name", "age", "score"):
            raise ValueError("不允许修改该字段")

        fields.append(f"{key}=%s")
        values.append(value)

    if not fields:
        raise ValueError("没有需要修改的数据")

    values.append(student_id)

    sql = f"UPDATE students SET {', '.join(fields)} WHERE id=%s"

    cursor.execute(sql, values)
    conn.commit()

    cursor.close()
    conn.close()

# 删除学生
def delete_student(student_id):
    conn = get_connection()
    cursor = conn.cursor()

    sql = "DELETE FROM students WHERE id = %s"

    cursor.execute(sql, (student_id,))
    conn.commit()

    cursor.close()
    conn.close()

# 查询学生总数

def get_students_count(min_score=None):
    conn = get_connection()
    cursor = conn.cursor()

    if min_score is not None:
        cursor.execute(
            "SELECT COUNT(*) FROM students WHERE score >= %s",
            (min_score,)
        )
    else:
        cursor.execute("SELECT COUNT(*) FROM students")

    total = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    return total

def get_search_students_count(keyword):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM students WHERE name LIKE %s",
        (f"%{keyword}%",)
    )

    total = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    return total

def search_students(keyword, page=1, page_size=10):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        try:
            offset = (page - 1) * page_size

            sql = """
                SELECT id, name, age, score
                FROM students
                WHERE name LIKE %s
                ORDER BY id ASC
                LIMIT %s OFFSET %s
            """

            cursor.execute(
                sql,
                (f"%{keyword}%", page_size, offset)
            )

            return cursor.fetchall()

        finally:
            cursor.close()

    finally:
        conn.close()