import pymysql
from database import get_connection


def get_courses(keyword=None, available_only=False):
    conn = get_connection()

    try:
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        try:
            # 第一次必须用 =，先创建 SQL
            sql = """
                SELECT
                    c.id AS course_id,
                    c.name AS course_name,
                    c.capacity,
                    COUNT(e.id) AS enrolled_count,
                    c.capacity - COUNT(e.id) AS remaining_seats
                FROM courses AS c
                LEFT JOIN enrollments AS e
                    ON c.id = e.course_id
            """

            params = []

            # 有关键词时，追加名称筛选
            if keyword is not None and keyword.strip():
                sql += " WHERE c.name LIKE %s"
                params.append(f"%{keyword.strip()}%")

            # 追加分组
            sql += """
                GROUP BY c.id, c.name, c.capacity
            """

            # 需要时，筛选还有名额的课程
            if available_only:
                sql += " HAVING c.capacity - COUNT(e.id) > 0"

            # 最后追加排序
            sql += " ORDER BY c.id"

            cursor.execute(sql, params)
            return cursor.fetchall()

        finally:
            cursor.close()

    finally:
        conn.close()

def get_student_courses(student_id):
    conn = get_connection()

    try:
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        try:
            sql = """
                SELECT
                    e.id AS enrollment_id,
                    c.id AS course_id,
                    c.name AS course_name
                FROM enrollments AS e
                JOIN courses AS c ON e.course_id = c.id
                WHERE e.student_id = %s
                ORDER BY c.id
            """

            cursor.execute(sql, (student_id,))
            return cursor.fetchall()

        finally:
            cursor.close()

    finally:
        conn.close()

def enroll_student(student_id, course_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        try:
            conn.begin()

            # 锁住这门课程，直到本次事务提交或回滚
            cursor.execute(
                "SELECT capacity FROM courses WHERE id = %s FOR UPDATE",
                (course_id,)
            )
            course = cursor.fetchone()

            if course is None:
                conn.rollback()
                return "course_not_found"

            # 检查学生是否存在，并防止选课期间被删除
            cursor.execute(
                "SELECT id FROM students WHERE id = %s FOR SHARE",
                (student_id,)
            )

            if cursor.fetchone() is None:
                conn.rollback()
                return "student_not_found"

            # 检查是否已经选过
            cursor.execute(
                """
                SELECT id
                FROM enrollments
                WHERE student_id = %s AND course_id = %s
                """,
                (student_id, course_id)
            )

            if cursor.fetchone() is not None:
                conn.rollback()
                return "already_enrolled"

            # 统计当前选课人数
            cursor.execute(
                "SELECT COUNT(*) FROM enrollments WHERE course_id = %s",
                (course_id,)
            )
            enrolled_count = cursor.fetchone()[0]
            capacity = course[0]

            if enrolled_count >= capacity:
                conn.rollback()
                return "course_full"

            # 满足条件，添加选课记录
            cursor.execute(
                """
                INSERT INTO enrollments (student_id, course_id)
                VALUES (%s, %s)
                """,
                (student_id, course_id)
            )

            conn.commit()
            return "success"

        finally:
            cursor.close()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

def unenroll_student(student_id, course_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        try:
            # 只删除这个学生对这门课的选课记录
            sql = """
                DELETE FROM enrollments
                WHERE student_id = %s AND course_id = %s
            """

            cursor.execute(sql, (student_id, course_id))

            # 在执行其他 SQL 前，保存本次删除的行数
            deleted_count = cursor.rowcount

            conn.commit()

            # 删除了 1 行返回 True，没有记录则返回 False
            return deleted_count == 1

        finally:
            cursor.close()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()