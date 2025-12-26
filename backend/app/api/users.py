"""User API endpoints."""

import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Header, Depends
from app.schemas.user import (
    UserCreateRequest,
    UserUpdateRequest,
    UserResponse,
    UserPreferencesUpdateRequest,
    SavedSearchRequest,
    SavedSearchResponse,
    SavedSearchListResponse,
    FavoriteToggleRequest,
    FavoriteListResponse,
    RecentPropertiesResponse,
    UserStatsResponse,
    AddRecentPropertyRequest
)
from app.models.user import User, SavedSearch
from app.services.user_service import user_service
from app.services.auth_service import auth_service

logger = logging.getLogger(__name__)
router = APIRouter()


async def get_current_user(authorization: Optional[str] = Header(None)) -> User:
    """Dependency to get current user from authorization header."""
    logger.info(f"=== get_current_user called with authorization: {authorization[:50] if authorization else 'None'}...")
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")

    token = authorization.replace("Bearer ", "")

    try:
        logger.info("Verifying token...")
        user_data = await auth_service.verify_token(token)
        logger.info(f"Token verified for uid: {user_data['uid']}")

        # Try to get user by firebase_uid
        logger.info(f"Looking for user with firebase_uid: {user_data['uid']}")
        user = await user_service.get_user_by_firebase_uid(user_data["uid"])
        logger.info(f"User lookup result: {user is not None}")

        # If user doesn't exist in Firestore, create it
        if not user:
            logger.info(f"User profile not found for firebase_uid {user_data['uid']}, creating...")
            from app.models.user import UserPreferences
            user = User(
                firebase_uid=user_data["uid"],
                email=user_data.get("email", ""),
                email_verified=False,
                preferences=UserPreferences()
            )
            user_id = await user_service.create_user(user)
            user.id = user_id
            logger.info(f"Created user profile: {user_id}")

            # Fetch the user back to ensure we have all fields
            user = await user_service.get_user(user_id)
            if not user:
                logger.error(f"Failed to fetch newly created user: {user_id}")
                raise HTTPException(status_code=500, detail="Failed to create user profile")

        logger.info(f"Returning user with id: {user.id}")
        return user
    except ValueError as e:
        logger.error(f"ValueError in get_current_user: {e}")
        raise HTTPException(status_code=401, detail=str(e))
    except HTTPException as e:
        logger.error(f"HTTPException in get_current_user: {e.status_code} - {e.detail}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error in get_current_user: {type(e).__name__}: {e}")
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.post("", response_model=UserResponse)
async def create_user(request: UserCreateRequest):
    """Create a new user."""
    try:
        user = User(
            firebase_uid=request.firebase_uid,
            email=request.email,
            display_name=request.display_name,
            photo_url=request.photo_url
        )

        user_id = await user_service.create_user(user)
        user.id = user_id

        return UserResponse(user=user)

    except Exception as e:
        logger.error(f"Error creating user: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# @router.get("/{user_id}", response_model=UserResponse)
# async def get_user(user_id: str):
#     """Get user by ID."""
#     try:
#         user = await user_service.get_user(user_id)
#         if not user:
#             raise HTTPException(status_code=404, detail="User not found")
#
#         return UserResponse(user=user)
#
#     except HTTPException:
#         raise
#     except Exception as e:
#         logger.error(f"Error getting user: {e}")
#         raise HTTPException(status_code=500, detail=str(e))


@router.get("/auth/{firebase_uid}", response_model=UserResponse)
async def get_user_by_firebase_uid(firebase_uid: str):
    """Get user by Firebase UID."""
    try:
        user = await user_service.get_user_by_firebase_uid(firebase_uid)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        return UserResponse(user=user)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting user: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(user_id: str, request: UserUpdateRequest):
    """Update user profile."""
    try:
        updates = {}
        if request.display_name is not None:
            updates['display_name'] = request.display_name
        if request.photo_url is not None:
            updates['photo_url'] = request.photo_url
        if request.preferences is not None:
            updates['preferences'] = request.preferences.dict()

        success = await user_service.update_user(user_id, updates)
        if not success:
            raise HTTPException(status_code=404, detail="User not found")

        user = await user_service.get_user(user_id)
        return UserResponse(user=user)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating user: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{user_id}/preferences", response_model=UserResponse)
async def update_preferences(user_id: str, request: UserPreferencesUpdateRequest):
    """Update user preferences."""
    try:
        user = await user_service.get_user(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Update preferences
        prefs = user.preferences.dict()
        update_data = request.dict(exclude_unset=True)
        prefs.update(update_data)

        success = await user_service.update_user(user_id, {'preferences': prefs})
        if not success:
            raise HTTPException(status_code=500, detail="Failed to update preferences")

        user = await user_service.get_user(user_id)
        return UserResponse(user=user)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating preferences: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# @router.post("/{user_id}/favorites", response_model=FavoriteListResponse)
# async def toggle_favorite(user_id: str, request: FavoriteToggleRequest):
#     """Toggle property favorite status."""
#     try:
#         user = await user_service.get_user(user_id)
#         if not user:
#             raise HTTPException(status_code=404, detail="User not found")
#
#         if request.is_favorite:
#             user.add_favorite(request.property_id)
#         else:
#             user.remove_favorite(request.property_id)
#
#         await user_service.update_user(
#             user_id,
#             {'favorite_property_ids': user.favorite_property_ids}
#         )
#
#         return FavoriteListResponse(
#             property_ids=user.favorite_property_ids,
#             total=len(user.favorite_property_ids)
#         )
#
#     except HTTPException:
#         raise
#     except Exception as e:
#         logger.error(f"Error toggling favorite: {e}")
#         raise HTTPException(status_code=500, detail=str(e))


# @router.get("/{user_id}/favorites", response_model=FavoriteListResponse)
# async def get_favorites(user_id: str):
#     """Get user's favorite properties."""
#     try:
#         user = await user_service.get_user(user_id)
#         if not user:
#             raise HTTPException(status_code=404, detail="User not found")
#
#         return FavoriteListResponse(
#             property_ids=user.favorite_property_ids,
#             total=len(user.favorite_property_ids)
#         )
#
#     except HTTPException:
#         raise
#     except Exception as e:
#         logger.error(f"Error getting favorites: {e}")
#         raise HTTPException(status_code=500, detail=str(e))
#
#
# @router.get("/{user_id}/recent", response_model=RecentPropertiesResponse)
# async def get_recent_properties(user_id: str):
#     """Get user's recently viewed properties."""
#     try:
#         user = await user_service.get_user(user_id)
#         if not user:
#             raise HTTPException(status_code=404, detail="User not found")
#
#         return RecentPropertiesResponse(
#             property_ids=user.recent_property_ids,
#             total=len(user.recent_property_ids)
#         )
#
#     except HTTPException:
#         raise
#     except Exception as e:
#         logger.error(f"Error getting recent properties: {e}")
#         raise HTTPException(status_code=500, detail=str(e))


@router.get("/{user_id}/stats", response_model=UserStatsResponse)
async def get_user_stats(user_id: str):
    """Get user statistics."""
    try:
        user = await user_service.get_user(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        return UserStatsResponse(
            total_searches=user.total_searches,
            total_chats=user.total_chats,
            favorite_count=len(user.favorite_property_ids),
            saved_searches_count=len(user.saved_searches),
            recent_properties_count=len(user.recent_property_ids)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting user stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# /me endpoints - authenticated user operations

@router.get("/me", response_model=UserResponse)
async def get_me(user: User = Depends(get_current_user)):
    """Get current authenticated user."""
    return UserResponse(user=user)


@router.patch("/me", response_model=UserResponse)
async def update_me(
    request: UserUpdateRequest,
    user: User = Depends(get_current_user)
):
    """Update current user profile."""
    return await update_user(user.id, request)


@router.patch("/me/preferences", response_model=UserResponse)
async def update_me_preferences(
    request: UserPreferencesUpdateRequest,
    user: User = Depends(get_current_user)
):
    """Update current user preferences."""
    return await update_preferences(user.id, request)


@router.get("/me/favorites", response_model=FavoriteListResponse)
async def get_me_favorites(user: User = Depends(get_current_user)):
    """Get current user's favorite properties."""
    try:
        from app.services.property_service import property_service
        from app.schemas.serializers import FlatPropertyResponse

        saved_properties = []
        for property_id in user.favorite_property_ids:
            # Fetch the full property details
            property_obj = await property_service.get_property(property_id)
            if property_obj:
                # Convert to flattened response
                flat_property = FlatPropertyResponse.from_property(property_obj)
                saved_properties.append({
                    "id": property_id,
                    "userId": user.id,
                    "propertyId": property_id,
                    "property": flat_property.dict(),
                    "savedAt": user.updated_at.isoformat() if user.updated_at else user.created_at.isoformat(),
                    "notes": None
                })

        return FavoriteListResponse(
            savedProperties=saved_properties,
            total=len(saved_properties)
        )
    except Exception as e:
        logger.error(f"Error getting favorites: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/me/favorites", response_model=FavoriteListResponse)
async def toggle_me_favorite(
    request: FavoriteToggleRequest,
    user: User = Depends(get_current_user)
):
    """Toggle property favorite status for current user."""
    try:
        from app.services.property_service import property_service
        from app.schemas.serializers import FlatPropertyResponse

        if request.is_favorite:
            user.add_favorite(request.property_id)
        else:
            user.remove_favorite(request.property_id)

        await user_service.update_user(
            user.id,
            {'favorite_property_ids': user.favorite_property_ids}
        )

        # Return the updated favorites list with full property details
        saved_properties = []
        for property_id in user.favorite_property_ids:
            property_obj = await property_service.get_property(property_id)
            if property_obj:
                flat_property = FlatPropertyResponse.from_property(property_obj)
                saved_properties.append({
                    "id": property_id,
                    "userId": user.id,
                    "propertyId": property_id,
                    "property": flat_property.dict(),
                    "savedAt": user.updated_at.isoformat() if user.updated_at else user.created_at.isoformat(),
                    "notes": request.notes
                })

        return FavoriteListResponse(
            savedProperties=saved_properties,
            total=len(saved_properties)
        )

    except Exception as e:
        logger.error(f"Error toggling favorite: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/me/recent", response_model=RecentPropertiesResponse)
async def get_me_recent(user: User = Depends(get_current_user)):
    """Get current user's recently viewed properties."""
    try:
        from app.services.property_service import property_service

        search_history = []
        for idx, property_id in enumerate(reversed(user.recent_property_ids[-20:])):
            # Fetch the property to get its address
            property_obj = await property_service.get_property(property_id)
            if property_obj:
                search_history.append({
                    "id": f"{user.id}_{property_id}_{idx}",
                    "address": property_obj.address.full_address,
                    "country": property_obj.address.country.value if hasattr(property_obj.address.country, 'value') else str(property_obj.address.country),
                    "timestamp": user.updated_at.isoformat() if user.updated_at else user.created_at.isoformat(),
                    "propertyId": property_id
                })

        return RecentPropertiesResponse(
            searchHistory=search_history,
            total=len(search_history)
        )
    except Exception as e:
        logger.error(f"Error getting recent properties: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/me/recent")
async def add_me_recent(
    request: AddRecentPropertyRequest,
    user: User = Depends(get_current_user)
):
    """Add property to current user's recently viewed."""
    try:
        user.add_recent_property(request.property_id)
        await user_service.update_user(
            user.id,
            {'recent_property_ids': user.recent_property_ids}
        )

        return {"success": True}

    except Exception as e:
        logger.error(f"Error adding recent property: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/me/recent")
async def clear_me_recent(user: User = Depends(get_current_user)):
    """Clear current user's recent properties."""
    try:
        await user_service.update_user(user.id, {'recent_property_ids': []})
        return {"success": True}

    except Exception as e:
        logger.error(f"Error clearing recent properties: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/me/alerts")
async def get_me_alerts(user: User = Depends(get_current_user)):
    """Get current user's price alerts (placeholder)."""
    # This is a placeholder - price alerts not yet implemented
    return {"alerts": [], "total": 0}


@router.post("/me/alerts")
async def create_me_alert(user: User = Depends(get_current_user)):
    """Create price alert for current user (placeholder)."""
    # This is a placeholder - price alerts not yet implemented
    raise HTTPException(status_code=501, detail="Price alerts not yet implemented")


@router.delete("/me/alerts/{alert_id}")
async def delete_me_alert(
    alert_id: str,
    user: User = Depends(get_current_user)
):
    """Delete price alert for current user (placeholder)."""
    # This is a placeholder - price alerts not yet implemented
    raise HTTPException(status_code=501, detail="Price alerts not yet implemented")
