"""Firebase Firestore client for data persistence."""

import logging
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone
import firebase_admin
from firebase_admin import credentials, firestore
from google.cloud.firestore_v1 import FieldFilter

from app.config.settings import get_settings
from app.models.property import Property
from app.models.user import User
from app.models.chat import Conversation

logger = logging.getLogger(__name__)
settings = get_settings()


class FirebaseClient:
    """Client for Firebase Firestore operations."""

    _instance: Optional['FirebaseClient'] = None
    _initialized: bool = False

    def __new__(cls):
        """Singleton pattern for Firebase client."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """Initialize Firebase client."""
        if not self._initialized:
            self._initialize_firebase()
            self.db = firestore.client()
            self._initialized = True

    def _initialize_firebase(self):
        """Initialize Firebase Admin SDK."""
        try:
            # Check if already initialized
            firebase_admin.get_app()
            logger.info("Firebase already initialized")
        except ValueError:
            # Initialize with credentials
            cred_dict = {
                "type": "service_account",
                "project_id": settings.FIREBASE_PROJECT_ID,
                "private_key": settings.FIREBASE_PRIVATE_KEY.replace('\\n', '\n'),
                "client_email": settings.FIREBASE_CLIENT_EMAIL,
                "token_uri": "https://oauth2.googleapis.com/token",
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            }
            cred = credentials.Certificate(cred_dict)
            firebase_admin.initialize_app(cred)
            logger.info("Firebase initialized successfully")

    # ==================== User Operations ====================

    def create_user(self, user: User) -> str:
        """
        Create a new user in Firestore.

        Args:
            user: User object

        Returns:
            Created user ID
        """
        try:
            user_dict = user.dict(exclude={'id'})
            doc_ref = self.db.collection('users').document()
            doc_ref.set(user_dict)
            logger.info(f"Created user: {doc_ref.id}")
            return doc_ref.id
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            raise

    def get_user(self, user_id: str) -> Optional[User]:
        """
        Get user by ID.

        Args:
            user_id: User ID

        Returns:
            User object or None
        """
        try:
            query = self.db.collection('users').where(
                filter=FieldFilter('firebase_uid', '==', user_id)
            ).limit(1)
            docs = query.get()

            if docs:
                doc = docs[0]
                data = doc.to_dict()
                data['id'] = doc.id
                return User(**data)
            return None
        except Exception as e:
            logger.error(f"Error getting user {user_id}: {e}")
            return None

    def get_user_by_firebase_uid(self, firebase_uid: str) -> Optional[User]:
        """
        Get user by Firebase auth UID.

        Args:
            firebase_uid: Firebase authentication UID

        Returns:
            User object or None
        """
        try:
            query = self.db.collection('users').where(
                filter=FieldFilter('firebase_uid', '==', firebase_uid)
            ).limit(1)
            docs = query.get()

            if docs:
                doc = docs[0]
                data = doc.to_dict()
                data['id'] = doc.id
                return User(**data)
            return None
        except Exception as e:
            logger.error(f"Error getting user by Firebase UID {firebase_uid}: {e}")
            return None

    def update_user(self, user_id: str, updates: Dict[str, Any]) -> bool:
        """
        Update user data.

        Args:
            user_id: User ID
            updates: Dictionary of fields to update

        Returns:
            True if successful
        """
        try:
            updates['updated_at'] = datetime.now(timezone.utc)
            self.db.collection('users').document(user_id).update(updates)
            logger.info(f"Updated user: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error updating user {user_id}: {e}")
            return False

    # ==================== Property Operations ====================

    def create_property(self, property: Property) -> str:
        """
        Create a new property in Firestore.

        Args:
            property: Property object

        Returns:
            Created property ID
        """
        try:
            property_dict = property.dict(exclude={'id'})
            doc_ref = self.db.collection('properties').document()
            doc_ref.set(property_dict)
            logger.info(f"Created property: {doc_ref.id}")
            return doc_ref.id
        except Exception as e:
            logger.error(f"Error creating property: {e}")
            raise

    def get_property(self, property_id: str) -> Optional[Property]:
        """
        Get property by ID.

        Args:
            property_id: Property ID

        Returns:
            Property object or None
        """
        try:
            doc = self.db.collection('properties').document(property_id).get()
            if doc.exists:
                data = doc.to_dict()
                data['id'] = doc.id
                return Property(**data)
            return None
        except Exception as e:
            logger.error(f"Error getting property {property_id}: {e}")
            return None

    def find_properties(
        self,
        filters: Dict[str, Any],
        limit: int = 20,
        offset: int = 0
    ) -> List[Property]:
        """
        Find properties matching filters.

        Args:
            filters: Filter dictionary
            limit: Results limit
            offset: Results offset

        Returns:
            List of Property objects
        """
        try:
            query = self.db.collection('properties')

            # Apply filters
            for field, value in filters.items():
                if value is not None:
                    query = query.where(filter=FieldFilter(field, '==', value))

            # Apply pagination
            query = query.offset(offset).limit(limit)

            docs = query.get()
            properties = []
            for doc in docs:
                data = doc.to_dict()
                data['id'] = doc.id
                properties.append(Property(**data))

            return properties
        except Exception as e:
            logger.error(f"Error finding properties: {e}")
            return []

    def update_property(self, property_id: str, updates: Dict[str, Any]) -> bool:
        """
        Update property data.

        Args:
            property_id: Property ID
            updates: Dictionary of fields to update

        Returns:
            True if successful
        """
        try:
            updates['updated_at'] = datetime.now(timezone.utc)
            self.db.collection('properties').document(property_id).update(updates)
            logger.info(f"Updated property: {property_id}")
            return True
        except Exception as e:
            logger.error(f"Error updating property {property_id}: {e}")
            return False

    # ==================== Conversation Operations ====================

    def create_conversation(self, conversation: Conversation) -> str:
        """
        Create a new conversation in Firestore.

        Args:
            conversation: Conversation object

        Returns:
            Created conversation ID
        """
        try:
            conv_dict = conversation.dict(exclude={'id'})
            doc_ref = self.db.collection('conversations').document()
            doc_ref.set(conv_dict)
            logger.info(f"Created conversation: {doc_ref.id}")
            return doc_ref.id
        except Exception as e:
            logger.error(f"Error creating conversation: {e}")
            raise

    def get_conversation(self, conversation_id: str) -> Optional[Conversation]:
        """
        Get conversation by ID.

        Args:
            conversation_id: Conversation ID

        Returns:
            Conversation object or None
        """
        try:
            doc = self.db.collection('conversations').document(conversation_id).get()
            if doc.exists:
                data = doc.to_dict()
                data['id'] = doc.id
                return Conversation(**data)
            return None
        except Exception as e:
            logger.error(f"Error getting conversation {conversation_id}: {e}")
            return None

    def get_user_conversations(
        self,
        property_id: str,
        limit: int = 20,
        offset: int = 0
    ) -> List[Conversation]:
        """
        Get conversations for a property.

        Args:
            property_id: Property ID to filter conversations
            limit: Results limit
            offset: Results offset

        Returns:
            List of Conversation objects
        """
        try:
            # Query without ordering to avoid index requirement
            query = (self.db.collection('conversations')
                     .where(filter=FieldFilter('context.active_property_id', '==', property_id))
                     .limit(limit))

            docs = query.get()
            conversations = []
            for doc in docs:
                data = doc.to_dict()
                data['id'] = doc.id
                conversations.append(Conversation(**data))

            # Sort in memory by updated_at
            conversations.sort(key=lambda c: c.updated_at if c.updated_at else c.created_at, reverse=True)

            # Apply offset after sorting
            if offset > 0:
                conversations = conversations[offset:]

            return conversations
        except Exception as e:
            logger.error(f"Error getting property conversations: {e}")
            return []

    def update_conversation(self, conversation_id: str, updates: Dict[str, Any]) -> bool:
        """
        Update conversation data.

        Args:
            conversation_id: Conversation ID
            updates: Dictionary of fields to update

        Returns:
            True if successful
        """
        try:
            updates['updated_at'] = datetime.now(timezone.utc)
            self.db.collection('conversations').document(conversation_id).update(updates)
            logger.info(f"Updated conversation: {conversation_id}")
            return True
        except Exception as e:
            logger.error(f"Error updating conversation {conversation_id}: {e}")
            return False

    def delete_conversation(self, conversation_id: str) -> bool:
        """
        Delete a conversation.

        Args:
            conversation_id: Conversation ID

        Returns:
            True if successful
        """
        try:
            self.db.collection('conversations').document(conversation_id).delete()
            logger.info(f"Deleted conversation: {conversation_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting conversation {conversation_id}: {e}")
            return False


# Global instance
firebase_client = FirebaseClient()
