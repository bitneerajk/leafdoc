"""
LeafDoc – Authentication Router
Handles user registration, login, logout, and profile management.
"""

import logging
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.db.session import get_db
from app.db.models import User, UserRole
from app.schemas.schemas import (
    UserRegister, UserLogin, UserResponse,
    TokenResponse, UserUpdate, PasswordChange, MessageResponse
)
from app.services.auth_service import (
    hash_password, verify_password,
    create_access_token, create_refresh_token, decode_token
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/auth", tags=["🔐 Authentication"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


# ── Dependency: get current user from JWT ─────────────────────────────────────
async def get_current_user(
    token: str         = Depends(oauth2_scheme),
    db:    AsyncSession = Depends(get_db),
) -> User:
    credentials_exception = HTTPException(
        status_code = status.HTTP_401_UNAUTHORIZED,
        detail      = "Invalid or expired token. Please log in again.",
        headers     = {"WWW-Authenticate": "Bearer"},
    )

    payload = decode_token(token)
    if payload is None:
        raise credentials_exception

    user_id = payload.get("sub")
    if user_id is None:
        raise credentials_exception

    result = await db.execute(select(User).where(User.id == int(user_id)))
    user   = result.scalar_one_or_none()

    if user is None:
        raise credentials_exception
    if not user.is_active:
        raise HTTPException(
            status_code = status.HTTP_403_FORBIDDEN,
            detail      = "Your account is inactive. Contact admin.",
        )
    return user


# ── Helper: find a user by username (user ID) or e-mail ───────────────────────
async def find_user_by_login(db: AsyncSession, identifier: str) -> User | None:
    """Return the user whose e-mail or username matches, ignoring case.

    A value containing '@' is treated as an e-mail address; anything else as a
    username. Usernames are stored in lower case at registration.
    """
    value = identifier.strip().lower()
    if "@" in value:
        query = select(User).where(func.lower(User.email) == value)
    else:
        query = select(User).where(User.username == value)
    result = await db.execute(query)
    return result.scalar_one_or_none()


# ── Dependency: admin only ────────────────────────────────────────────────────
async def get_admin_user(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code = status.HTTP_403_FORBIDDEN,
            detail      = "Admin access required.",
        )
    return current_user


# ── POST /register ────────────────────────────────────────────────────────────
@router.post("/register", response_model=UserResponse,
             status_code=status.HTTP_201_CREATED,
             summary="Register a new user")
async def register(data: UserRegister, db: AsyncSession = Depends(get_db)):
    """
    Register a new LeafDoc user account.
    - Validates email uniqueness
    - Validates username uniqueness
    - Hashes password with bcrypt (12 rounds)
    """
    # Check email exists
    result = await db.execute(select(User).where(User.email == data.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code = status.HTTP_409_CONFLICT,
            detail      = "An account with this email already exists.",
        )

    # Check username exists
    result = await db.execute(select(User).where(User.username == data.username))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code = status.HTTP_409_CONFLICT,
            detail      = "This username is already taken. Try another.",
        )

    # Create user
    user = User(
        username      = data.username,
        email         = data.email,
        password_hash = hash_password(data.password),
        full_name     = data.full_name,
        phone         = data.phone,
        location      = data.location,
        role          = UserRole.USER,
        is_active     = True,
    )
    db.add(user)
    await db.flush()

    logger.info(f"✅ New user registered: {user.email}")
    return UserResponse.model_validate(user)


# ── POST /login ───────────────────────────────────────────────────────────────
@router.post("/login", response_model=TokenResponse,
             summary="Login and get JWT tokens")
async def login(data: UserLogin, db: AsyncSession = Depends(get_db)):
    """
    Authenticate user and return JWT access + refresh tokens.
    - Access token expires in 60 minutes
    - Refresh token expires in 7 days
    """
    # Find user by username (user ID) or e-mail
    user = await find_user_by_login(db, data.identifier)

    # Verify credentials
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = "Incorrect username/email or password.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code = status.HTTP_403_FORBIDDEN,
            detail      = "Account is inactive. Contact administrator.",
        )

    # Update last login
    user.last_login = datetime.now(timezone.utc)
    await db.flush()

    # Generate tokens
    token_data     = {"sub": str(user.id), "role": user.role}
    access_token   = create_access_token(token_data)
    refresh_token  = create_refresh_token(token_data)

    logger.info(f"✅ User logged in: {user.email}")

    return TokenResponse(
        access_token  = access_token,
        refresh_token = refresh_token,
        user          = UserResponse.model_validate(user),
    )


# ── POST /login/form ──────────────────────────────────────────────────────────
@router.post("/login/form", response_model=TokenResponse,
             summary="Login via OAuth2 form (for Swagger UI)")
async def login_form(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db:        AsyncSession              = Depends(get_db),
):
    """OAuth2 compatible login endpoint — used by Swagger UI Authorize button."""
    user = await find_user_by_login(db, form_data.username)

    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = "Incorrect username/email or password.",
        )

    token_data    = {"sub": str(user.id), "role": user.role}
    access_token  = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    return TokenResponse(
        access_token  = access_token,
        refresh_token = refresh_token,
        user          = UserResponse.model_validate(user),
    )


# ── POST /refresh ─────────────────────────────────────────────────────────────
@router.post("/refresh", response_model=dict,
             summary="Refresh access token")
async def refresh_token(
    refresh_token: str,
    db:            AsyncSession = Depends(get_db),
):
    """Use a refresh token to get a new access token."""
    payload = decode_token(refresh_token)

    if payload is None or payload.get("type") != "refresh":
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = "Invalid or expired refresh token.",
        )

    user_id = payload.get("sub")
    result  = await db.execute(select(User).where(User.id == int(user_id)))
    user    = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = "User not found or inactive.",
        )

    new_access_token = create_access_token({"sub": str(user.id), "role": user.role})
    return {"access_token": new_access_token, "token_type": "bearer"}


# ── GET /me ───────────────────────────────────────────────────────────────────
@router.get("/me", response_model=UserResponse,
            summary="Get current user profile")
async def get_me(current_user: User = Depends(get_current_user)):
    """Return the currently authenticated user's profile."""
    return UserResponse.model_validate(current_user)


# ── PATCH /me ─────────────────────────────────────────────────────────────────
@router.patch("/me", response_model=UserResponse,
              summary="Update user profile")
async def update_profile(
    data:         UserUpdate,
    db:           AsyncSession = Depends(get_db),
    current_user: User         = Depends(get_current_user),
):
    """Update the current user's profile (name, phone, location)."""
    if data.full_name is not None:
        current_user.full_name = data.full_name
    if data.phone is not None:
        current_user.phone = data.phone
    if data.location is not None:
        current_user.location = data.location

    await db.flush()
    logger.info(f"✅ Profile updated: {current_user.email}")
    return UserResponse.model_validate(current_user)


# ── POST /change-password ─────────────────────────────────────────────────────
@router.post("/change-password", response_model=MessageResponse,
             summary="Change user password")
async def change_password(
    data:         PasswordChange,
    db:           AsyncSession = Depends(get_db),
    current_user: User         = Depends(get_current_user),
):
    """Change the authenticated user's password."""
    if not verify_password(data.current_password, current_user.password_hash):
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail      = "Current password is incorrect.",
        )

    current_user.password_hash = hash_password(data.new_password)
    await db.flush()

    logger.info(f"✅ Password changed: {current_user.email}")
    return MessageResponse(message="Password changed successfully.")
