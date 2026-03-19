from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from database.connection import engine
from models.users import User, UserSignUp, UserLogin

user_router = APIRouter(prefix="/users", tags=["Users"])

def get_session():
    with Session(engine) as session:
        yield session

@user_router.post("/signup")
async def signup(user: UserSignUp, session: Session = Depends(get_session)):
    new_user = User(**user.dict())
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    return {"message": "User created successfully", "user_id": new_user.id}

@user_router.post("/login")
async def login(user: UserLogin, session: Session = Depends(get_session)):
    # Simple check (in production, verify hashed password)
    statement = select(User).where(User.username == user.username)
    result = session.exec(statement).first()
    if not result or result.password != user.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"message": "Login successful", "user_id": result.id}

@user_router.get("")
async def read_users(session: Session = Depends(get_session)):
    statement = select(User)
    results = session.exec(statement).all()
    return results

@user_router.get("/{user_id}")
async def read_user(user_id: int, session: Session = Depends(get_session)):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user