from user_crud import register_user

result = register_user("zhangsan", "123456")

if result:
    print("注册成功")
else:
    print("用户名已存在")