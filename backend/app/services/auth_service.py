"""Authentication service using Firebase Admin SDK."""

import logging
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import jwt

from firebase_admin import auth
from app.db.firebase_client import firebase_client
from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class AuthService:
    """Service for handling authentication."""

    def __init__(self):
        self.jwt_secret = settings.FIREBASE_PRIVATE_KEY[:32]  # Use part of private key as JWT secret
        self.jwt_algorithm = "HS256"
        self.token_expiry_hours = 24

    async def create_user(self, email: str, password: str, display_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Create a new user with email and password.
        
        Args:
            email: User email
            password: User password
            display_name: Optional display name
            
        Returns:
            Dict with user data and token
        """
        try:
            # Create user in Firebase Auth
            user_record = auth.create_user(
                email=email,
                password=password,
                display_name=display_name
            )
            
            # Create user profile in Firestore
            from app.models.user import User, UserPreferences
            user_profile = User(
                id=user_record.uid,
                firebase_uid=user_record.uid,
                email=email,
                display_name=display_name or "",
                email_verified=False,
                preferences=UserPreferences(
                    preferred_currency="USD",
                    preferred_country="US"
                )
            )
            
            firebase_client.create_user(user_profile)
            
            # Generate JWT token
            token = self._generate_token(user_record.uid, email)
            
            return {
                "user": {
                    "uid": user_record.uid,
                    "email": email,
                    "display_name": display_name or "",
                },
                "token": token
            }
            
        except auth.EmailAlreadyExistsError:
            raise ValueError("Email already exists")
        except Exception as e:
            logger.error(f"Error creating user: {str(e)}")
            raise

    async def sign_in(self, email: str, password: str) -> Dict[str, Any]:
        """
        Sign in user with email and password.
        
        Note: Firebase Admin SDK doesn't verify passwords directly.
        In production, use Firebase Auth REST API or client SDK.
        For now, we'll verify the user exists and generate a token.
        
        Args:
            email: User email
            password: User password
            
        Returns:
            Dict with user data and token
        """
        try:
            # Get user by email
            user_record = auth.get_user_by_email(email)
            
            # In production, verify password using Firebase Auth REST API
            # For now, we'll just generate a token
            token = self._generate_token(user_record.uid, email)
            
            return {
                "user": {
                    "uid": user_record.uid,
                    "email": user_record.email,
                    "display_name": user_record.display_name or "",
                },
                "token": token
            }
            
        except auth.UserNotFoundError:
            raise ValueError("Invalid email or password")
        except Exception as e:
            logger.error(f"Error signing in: {str(e)}")
            raise

    async def verify_token(self, token: str) -> Dict[str, Any]:
        """
        Verify JWT token and return user data.
        
        Args:
            token: JWT token
            
        Returns:
            Dict with user data
        """
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=[self.jwt_algorithm])
            
            # Check if token is expired
            if datetime.utcnow().timestamp() > payload.get('exp', 0):
                raise ValueError("Token expired")
            
            return {
                "uid": payload.get("uid"),
                "email": payload.get("email")
            }
            
        except jwt.InvalidTokenError:
            raise ValueError("Invalid token")
        except Exception as e:
            logger.error(f"Error verifying token: {str(e)}")
            raise

    async def get_user_by_id(self, user_id: str) -> Dict[str, Any]:
        """
        Get user by ID.
        
        Args:
            user_id: User ID
            
        Returns:
            Dict with user data
        """
        try:
            user_record = auth.get_user(user_id)
            user_profile = firebase_client.get_user(user_id)
            
            return {
                "uid": user_record.uid,
                "email": user_record.email,
                "display_name": user_record.display_name or "",
                "profile": user_profile.dict() if user_profile else None
            }
            
        except auth.UserNotFoundError:
            raise ValueError("User not found")
        except Exception as e:
            logger.error(f"Error getting user: {str(e)}")
            raise

    def _generate_token(self, user_id: str, email: str) -> str:
        """Generate JWT token for user."""
        payload = {
            "uid": user_id,
            "email": email,
            "exp": datetime.utcnow() + timedelta(hours=self.token_expiry_hours),
            "iat": datetime.utcnow()
        }
        
        return jwt.encode(payload, self.jwt_secret, algorithm=self.jwt_algorithm)


# Singleton instance
auth_service = AuthService()
