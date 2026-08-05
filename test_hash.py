from app.utils.security import hash_password, verify_password

password = "ayush123"

hashed = hash_password(password)

print("Original :", password)
print("Hashed   :", hashed)

print("Correct Password:", verify_password("ayush123", hashed))
print("Wrong Password  :", verify_password("hello123", hashed))