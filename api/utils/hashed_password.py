from pwdlib import PasswordHash

# Создаём экземпляр класса PasswordHash с рекомендуемыми параметрами для хэширования пароля (argon2)
password_hash = PasswordHash.recommended()

# Функция хэширования пароля
def hash_password(password: str) -> str:
    return password_hash.hash(password)

# Функция проверки хэша пароля (при входе в аккаунт сравниваются хэши введённого пароля и пароля в бд)
def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)
