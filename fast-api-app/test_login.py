from user_crud import login_user

result = login_user("lisi", "111111")

if result:
    print("登录成功")
else:
    print("用户名或密码错误")