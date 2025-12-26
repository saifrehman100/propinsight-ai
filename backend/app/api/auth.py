"""Authentication API endpoints."""

import logging
from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel, EmailStr
from typing import Optional

from app.services.auth_service import auth_service

logger = logging.getLogger(__name__)
router = APIRouter()


class SignUpRequest(BaseModel):
    """Sign up request model."""
    email: EmailStr
    password: str
    display_name: Optional[str] = None


class SignInRequest(BaseModel):
    """Sign in request model."""
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    """Authentication response model."""
    user: dict
    token: str


@router.post("/signup", response_model=AuthResponse)
async def signup(request: SignUpRequest):
    """
    Create a new user account.
    
    Args:
        request: Sign up request with email, password, and optional display name
        
    Returns:
        User data and JWT token
    """
    try:
        result = await auth_service.create_user(
            email=request.email,
            password=request.password,
            display_name=request.display_name
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Signup error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create account")


@router.post("/signin", response_model=AuthResponse)
async def signin(request: SignInRequest):
    """
    Sign in with email and password.
    
    Args:
        request: Sign in request with email and password
        
    Returns:
        User data and JWT token
    """
    try:
        result = await auth_service.sign_in(
            email=request.email,
            password=request.password
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        logger.error(f"Sign in error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to sign in")


@router.get("/me")
async def get_current_user(authorization: Optional[str] = Header(None)):
    """
    Get current user from JWT token.
    
    Args:
        authorization: Authorization header with Bearer token
        
    Returns:
        Current user data
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")
    
    token = authorization.replace("Bearer ", "")
    
    try:
        user_data = await auth_service.verify_token(token)
        user = await auth_service.get_user_by_id(user_data["uid"])
        return user
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        logger.error(f"Get current user error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get user")


@router.post("/verify")
async def verify_token(authorization: Optional[str] = Header(None)):
    """
    Verify JWT token.
    
    Args:
        authorization: Authorization header with Bearer token
        
    Returns:
        Token validity status
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")
    
    token = authorization.replace("Bearer ", "")
    
    try:
        user_data = await auth_service.verify_token(token)
        return {"valid": True, "user": user_data}
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        logger.error(f"Verify token error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to verify token")
