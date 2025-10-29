from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.auth import authenticate_user, create_access_token, create_user, get_current_user
from app.core.logging import get_logger
from app.models.chat import User
from app.schemas.chat import Token, UserCreate, User, LoginRequest
from datetime import timedelta
from app.core.config import settings

# Get logger for auth endpoints
logger = get_logger(__name__)

router = APIRouter()

@router.post("/register", response_model=User)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """Register a new user"""
    logger.info(f"User registration attempt for username: {user_data.username}")
    
    try:
        # Validate input data
        if len(user_data.username) < 3:
            logger.warning(f"Registration failed: Username too short for {user_data.username}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username must be at least 3 characters long"
            )
        
        if len(user_data.password) < 6:
            logger.warning(f"Registration failed: Password too short for {user_data.username}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password must be at least 6 characters long"
            )
        
        # Create user
        user = await create_user(db, user_data.username, user_data.email, user_data.password)
        
        if not user:
            logger.warning(f"Registration failed: Could not create user {user_data.username}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username or email already exists"
            )
        
        logger.info(f" User {user_data.username} registered successfully with ID {user.id}")
        return User(
            id=user.id,
            username=user.username,
            email=user.email,
            created_at=user.created_at
        )
        
    except HTTPException:
        logger.warning(f"HTTP exception during registration for {user_data.username}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error during registration for {user_data.username}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during registration"
        )

@router.post("/login", response_model=Token)
async def login(login_data: LoginRequest, db: AsyncSession = Depends(get_db)):
    """Login user and return access token"""
    logger.info(f"Login attempt for username: {login_data.username}")
    
    try:
        # Authenticate user
        user = await authenticate_user(db, login_data.username, login_data.password)
        
        if not user:
            logger.warning(f"Login failed: Invalid credentials for {login_data.username}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Create access token
        access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
        access_token = create_access_token(
            data={"sub": user.username}, expires_delta=access_token_expires
        )
        
        logger.info(f" User {login_data.username} logged in successfully")
        return {"access_token": access_token, "token_type": "bearer"}
        
    except HTTPException:
        logger.warning(f"HTTP exception during login for {login_data.username}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error during login for {login_data.username}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during login"
        )

@router.get("/me", response_model=User)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    logger.debug(f"User info requested for: {current_user.username}")
    
    try:
        return User(
            id=current_user.id,
            username=current_user.username,
            email=current_user.email,
            created_at=current_user.created_at
        )
    except Exception as e:
        logger.error(f"Error retrieving user info for {current_user.username}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error retrieving user info"
        )
