from fastapi import FastAPI, HTTPException, status, Depends
from pydantic import BaseModel
from typing import List, Optional
from db import test_users
from fastapi.staticfiles import StaticFiles
from fastapi.security import OAuth2PasswordBearer

app = FastAPI()

app.mount("/images", StaticFiles(directory="images"), name="images")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

class User(BaseModel):
    id: int
    username: str
    avatarUrl: str
    subcribersAmount: int
    firstName: Optional[str] = ""
    lastName: Optional[str] = ""
    isActive: bool
    stack: List[str] = []
    city: Optional[str] = ""
    description: Optional[str] = ""


class TokenRequest(BaseModel):
  username: str
  password: str


class TokenResponse(BaseModel):
  access_token: str
  refresh_token: str
  token_type: str


async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
  mock_prefix = "mock_access_"
  if not token.startswith(mock_prefix):
    raise HTTPException(
      status_code=status.HTTP_401_UNAUTHORIZED,
      detail="Invalid Token"
    )

  target_username = token.replace(mock_prefix, "")

  user_dict = next((u for u in test_users if u["username"] == target_username), None)

  if user_dict is None:
    raise HTTPException(
      status_code=status.HTTP_401_UNAUTHORIZED,
      detail="User not found"
    )
  
  return User(**user_dict)


class RefreshRequest(BaseModel):
  refresh_token: str


@app.post("/auth/refresh", response_model=TokenResponse)
async def refresh_token(payload: RefreshRequest):
  mock_prefix = "mock_refresh_token_"

  if not payload.refresh_token.startswith(mock_prefix):
    raise HTTPException(
      status_code=status.HTTP_401_UNAUTHORIZED,
      detail="Invalid Refresh Token"
    )

  target_password = payload.refresh_token.replace(mock_prefix, "")

  user = next((u for u in test_users if u["password"] == target_password), None)

  if user:
    # Return new tokens, so as by login
    return {
      "access_token": f"mock_access_{user["username"]}",
      "refresh_token": f"mock_refresh_token_{user["password"]}",
      "token_type": "bearer"
    }

  raise HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Session expired. Please log in again."
  )


@app.post("/auth/token", response_model=TokenResponse)
async def login(payload: TokenRequest):
  # Lock for user by username, password
  user = next((u for u in test_users if u["username"] == payload.username and
    u["password"] == payload.password), None)
  
  if user:
    return {
      "access_token":  f"mock_access_{user['username']}",
      "refresh_token": f"mock_refresh_token_{user['password']}",
      "token_type": "bearer"
    }

  raise HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Wrong username or password!"
  )


@app.get("/account/me", response_model=User)
async def get_me(current_user: User = Depends(get_current_user)):
  return current_user


@app.get("/account/test_accounts", response_model=List[User])
async def get_test_accounts():
  return test_users