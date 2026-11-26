import jwt
from datetime import datetime, timedelta, timezone

# 密钥：服务器用它给 Token 签名
SECRET_KEY = "my-secret-key-12345678901234567890"

# 1. 准备 Token 里面的数据
payload = {
    "sub": "lisi",
    "exp": datetime.now(timezone.utc) + timedelta(minutes=30)
}

# 2. 生成 Token
token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")

print("生成的 Token：")
print(token)

# 3. 解析并验证 Token
decoded = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])

print("解析后的内容：")
print(decoded)

import base64

# 把 Token 按照 . 分成三部分
parts = token.split(".")

# 解码第一部分 Header
header = base64.urlsafe_b64decode(parts[0] + "==").decode("utf-8")

# 解码第二部分 Payload
payload_data = base64.urlsafe_b64decode(parts[1] + "==").decode("utf-8")

print("Header：", header)
print("Payload：", payload_data)