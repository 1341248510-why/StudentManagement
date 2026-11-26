from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field, field_validator, model_validator
from user_crud import register_user, login_user
from pathlib import Path as FilePath
from fastapi.responses import FileResponse
from token_utils import create_access_token
from student_crud import get_students_count,search_students, get_search_students_count
from auth_utils import get_current_user, get_admin_user
from typing import Self
from fastapi import Path
from course_crud import unenroll_student
from course_crud import enroll_student
from course_crud import get_courses, get_student_courses
from student_crud import (
    get_all_students,
    get_student_by_id,
    add_student,
    update_student,
    delete_student
)
app = FastAPI()
class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=20)
    password: str = Field(..., min_length=8, max_length=20)
    confirm_password: str = Field(..., min_length=8, max_length=20)

    @model_validator(mode="after")
    def check_password(self) -> Self:
        if self.password != self.confirm_password:
            raise ValueError("两次输入的密码不一致")
        return self

class LoginRequest(BaseModel):
    username: str
    password: str

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:63342",
        "http://127.0.0.1:63342"
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

class EnrollmentRequest(BaseModel):
    student_id: int = Field(gt=0)
    course_id: int = Field(gt=0)
# 学生请求数据模型
class Student(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    age: int = Field(ge=0, le=150)
    score: float = Field(default=0, ge=0, le=100)

# 一门课程的返回格式
class CourseResponse(BaseModel):
    course_id: int
    course_name: str
    capacity: int
    enrolled_count: int
    remaining_seats: int


# 整个课程列表的返回格式
class CourseListResponse(BaseModel):
    courses: list[CourseResponse]

class StudentUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=50
    )
    age: int | None = Field(
        default=None,
        ge=0,
        le=150
    )
    score: float | None = Field(
        default=None,
        ge=0,
        le=100
    )

    @field_validator("name", mode="before")
    @classmethod
    def clean_name(cls, value):
        if isinstance(value, str):
            value = value.strip()

            if not value:
                raise ValueError("姓名不能全是空格")

        return value

@app.post(
    "/enrollments",
    status_code=201,
    dependencies=[Depends(get_admin_user)],
    tags=["选课管理"],
    summary="为学生选课"
)
def create_enrollment(request: EnrollmentRequest):
    # 把前端提交的两个编号交给数据库函数
    result = enroll_student(
        request.student_id,
        request.course_id
    )

    if result == "course_not_found":
        raise HTTPException(
            status_code=404,
            detail="课程不存在"
        )

    if result == "student_not_found":
        raise HTTPException(
            status_code=404,
            detail="学生不存在"
        )

    if result == "already_enrolled":
        raise HTTPException(
            status_code=409,
            detail="该学生已经选过这门课"
        )

    if result == "course_full":
        raise HTTPException(
            status_code=409,
            detail="课程已满，无法选课"
        )

    if result != "success":
        raise HTTPException(
            status_code=500,
            detail="选课结果异常"
        )

    return {
        "message": "选课成功",
        "student_id": request.student_id,
        "course_id": request.course_id
    }

@app.post("/register",
          status_code=201,
          tags=["用户管理"],
          summary="账号注册"
          )
def register(request: RegisterRequest):

    result = register_user(
        request.username,
        request.password
    )

    if result:
        return {"message": "注册成功"}

    else:
        raise HTTPException(
            status_code=409,
            detail="用户名已存在"
        )

# main.py 所在的文件夹
BASE_DIR = FilePath(__file__).resolve().parent


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(BASE_DIR / "index.html")

# 查询所有学生
@app.get("/students", dependencies=[Depends(get_current_user)])
def read_students(
    page: int = 1,
    page_size: int = 10,
    min_score: float | None = None,
    order: str | None = None
):
    if page < 1 or page_size < 1 or page_size > 100:
        raise HTTPException(
            status_code=400,
            detail="分页参数不合法"
        )

    if order not in (None, "asc", "desc"):
        raise HTTPException(
            status_code=400,
            detail="排序参数只能是 asc 或 desc"
        )

    students = get_all_students(page, page_size, min_score, order)
    total = get_students_count(min_score)
    total_pages = (total + page_size - 1) // page_size

    return {
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": total_pages,
        "students": [
            {
                "id": student[0],
                "name": student[1],
                "age": student[2],
                "score": student[3]
            }
            for student in students
        ]
    }


@app.get("/students/search", dependencies=[Depends(get_current_user)])
def search_students_api(
    keyword: str,
    page: int = 1,
    page_size: int = 10
):
    if not keyword.strip():
        raise HTTPException(status_code=400, detail="搜索关键词不能为空")

    if page < 1 or page_size < 1 or page_size > 100:
        raise HTTPException(status_code=400, detail="分页参数不合法")

    students = search_students(keyword, page, page_size)
    total = get_search_students_count(keyword)
    total_pages = (total + page_size - 1) // page_size

    return {
        "keyword": keyword,
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": total_pages,
        "students": [
            {
                "id": student[0],
                "name": student[1],
                "age": student[2],
                "score": student[3]
            }
            for student in students
        ]
    }

# 根据 ID 查询学生
@app.get("/students/{student_id}", dependencies=[Depends(get_current_user)])
def read_student(student_id: int):
    student = get_student_by_id(student_id)

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="学生不存在"
        )

    return {
        "student_id": student_id,
        "student": {
            "id": student[0],
            "name": student[1],
            "age": student[2],
            "score": student[3]
        },
        "message": "查询成功"
    }


# 添加学生
@app.post("/students/", dependencies=[Depends(get_current_user)])
def create_student(student: Student):
    add_student(
        student.name,
        student.age,
        student.score
    )

    return {
        "student": student.model_dump(),
        "message": "添加成功"
    }


# 修改学生
@app.patch("/students/{student_id}", dependencies=[Depends(get_current_user)])
def update_student_api(student_id: int, student: StudentUpdate):
    if get_student_by_id(student_id) is None:
        raise HTTPException(
            status_code=404,
            detail="学生不存在"
        )

    data = student.model_dump(exclude_unset=True)

    if not data:
        raise HTTPException(
            status_code=400,
            detail="没有需要修改的数据"
        )

    update_student(student_id, data)

    return {
        "student_id": student_id,
        "updated_data": data,
        "message": "修改成功"
    }

# 删除学生
@app.delete("/students/{student_id}", dependencies=[Depends(get_admin_user)])
def delete_student_api(student_id: int):
    if get_student_by_id(student_id) is None:
        raise HTTPException(
            status_code=404,
            detail="学生不存在"
        )

    delete_student(student_id)

    return {
        "student_id": student_id,
        "message": "删除成功"
    }

@app.post(
    path="/login",
    tags = ["用户管理"],
    summary = "账号登陆"
)
def login(request: LoginRequest):
    result = login_user(request.username, request.password)

    if result:
        token = create_access_token(
            result["username"],
            result["role"]
        )

        return {
            "message": "登录成功",
            "access_token": token,
            "token_type": "bearer"
        }
    else:
        raise HTTPException(status_code=401, detail="用户名或密码错误")

@app.get(
    "/courses",
    response_model=CourseListResponse,
    dependencies=[Depends(get_current_user)],
    tags=["课程管理"],
    summary="查看课程列表",
    description="查询所有课程，以及每门课程的已选人数和剩余名额。"
)
def read_courses(
    keyword: str | None = None,
    available_only: bool = False
):
    courses = get_courses(keyword, available_only)

    return {"courses": courses}
@app.get(
    "/students/{student_id}/courses",
    dependencies=[Depends(get_admin_user)]
)
def read_student_courses(student_id: int):
    # 先区分“学生不存在”和“学生存在但没有选课”
    if get_student_by_id(student_id) is None:
        raise HTTPException(
            status_code=404,
            detail="学生不存在"
        )

    courses = get_student_courses(student_id)

    return {
        "student_id": student_id,
        "courses": courses
    }

@app.delete(
    "/students/{student_id}/courses/{course_id}",
    dependencies=[Depends(get_admin_user)],
    tags=["选课管理"],
    summary="为学生退课"
)
def delete_enrollment(
    student_id: int = Path(gt=0, description="学生编号，必须大于 0"),
    course_id: int = Path(gt=0, description="课程编号，必须大于 0")
):
    success = unenroll_student(student_id, course_id)

    if not success:
        raise HTTPException(
            status_code=404,
            detail="选课记录不存在"
        )

    return {
        "message": "退课成功",
        "student_id": student_id,
        "course_id": course_id
    }