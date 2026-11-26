from pwdlib import PasswordHash

# 创建密码哈希工具
password_hash = PasswordHash.recommended()

# 用户输入的原始密码
password = "123456"

# 对密码进行哈希
hashed_password = password_hash.hash(password)

print("原始密码：", password)
print("哈希后的密码：", hashed_password)

# 验证密码
result = password_hash.verify("123456", hashed_password)
print("密码验证结果：", result)