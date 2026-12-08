from hashlib import scrypt
from hmac import compare_digest
from secrets import token_bytes

from fastapi import APIRouter, HTTPException
from pymongo.errors import DuplicateKeyError

from models.users import Credentials
from storage import Account

router = APIRouter(prefix="/user", tags=["Пользователи"])


def digest(password: str, salt: bytes) -> bytes:
    return scrypt(password.encode(), salt=salt, n=16384, r=8, p=1)


@router.post("/signup", status_code=201)
async def signup(data: Credentials):
    email = data.email.casefold()
    salt = token_bytes(16)
    account = Account(email=email, salt=salt.hex(), password_hash=digest(data.password, salt).hex())
    try:
        await account.insert()
    except DuplicateKeyError:
        raise HTTPException(409, "Пользователь уже зарегистрирован") from None
    return {"message": "Пользователь зарегистрирован"}


@router.post("/signin")
async def signin(data: Credentials):
    user = await Account.find_one(Account.email == data.email.casefold())
    if user is None:
        raise HTTPException(404, "Пользователь не найден")
    if not compare_digest(digest(data.password, bytes.fromhex(user.salt)).hex(), user.password_hash):
        raise HTTPException(403, "Неверный пароль")
    return {"message": "Вход выполнен"}
