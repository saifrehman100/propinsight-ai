"""Property API endpoints."""

import logging
from fastapi import APIRouter, HTTPException, Depends
from typing import List

from app.schemas.property import (
    PropertySearchRequest,
    PropertyResponse,
    PropertyListResponse,
    PropertyFilterRequest,
    PropertyAnalysisRequest,
    PropertyAnalysisResponse,
    PropertyUpdateRequest,
    ComparablesRequest,
    ComparablesResponse
)
from app.schemas.serializers import FlatPropertyResponse
from app.services.property_service import property_service
from app.services.ai_service import ai_service
from app.utils.address_parser import address_parser

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/search", response_model=PropertyResponse)
async def search_property(request: PropertySearchRequest):
    """Search for a property by address."""
    try:
        # Parse address
        logger.info(f"Searching for address: {request.address}, country: {request.country}")
        address = address_parser.parse(request.address, request.country)
        if not address:
            error_msg = (
                "Invalid address format. Please use: 'Street, City, State ZIP' "
                f"(e.g., '123 Main St, New York, NY 10001' for US or "
                f"'123 Main St, Toronto, ON M5H 2N2' for Canada)"
            )
            logger.warning(f"Address parse failed for: {request.address}")
            raise HTTPException(status_code=400, detail=error_msg)

        # Search property
        property_obj = await property_service.search_property(address)
        if not property_obj:
            raise HTTPException(status_code=404, detail="Property not found")

        # Convert to flattened response
        flat_property = FlatPropertyResponse.from_property(property_obj)
        return PropertyResponse(property=flat_property)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching property: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{property_id}", response_model=PropertyResponse)
async def get_property(property_id: str):
    """Get property by ID."""
    try:
        property_obj = await property_service.get_property(property_id)
        if not property_obj:
            raise HTTPException(status_code=404, detail="Property not found")

        # Convert to flattened response
        flat_property = FlatPropertyResponse.from_property(property_obj)
        return PropertyResponse(property=flat_property)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting property: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/filter", response_model=PropertyListResponse)
async def filter_properties(request: PropertyFilterRequest):
    """Filter properties by criteria."""
    try:
        # Build filters
        filters = {}
        if request.city:
            filters['address.city'] = request.city
        if request.state:
            filters['address.state'] = request.state
        if request.property_types:
            filters['property_type'] = request.property_types[0]  # Simplified

        properties = await property_service.find_properties(
            filters=filters,
            limit=request.limit,
            offset=request.offset
        )

        return PropertyListResponse(
            properties=properties,
            total=len(properties),
            limit=request.limit,
            offset=request.offset
        )

    except Exception as e:
        logger.error(f"Error filtering properties: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{property_id}/analyze", response_model=PropertyAnalysisResponse)
async def analyze_property(property_id: str, request: PropertyAnalysisRequest):
    """Generate AI analysis for a property."""
    try:
        property_obj = await property_service.get_property(property_id)
        if not property_obj:
            raise HTTPException(status_code=404, detail="Property not found")

        analysis = await ai_service.analyze_property(
            property_obj,
            include_comparables=request.include_comparables
        )

        return PropertyAnalysisResponse(analysis=analysis)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing property: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{property_id}/comparables", response_model=ComparablesResponse)
async def get_comparables(property_id: str, request: ComparablesRequest):
    """Get comparable properties."""
    try:
        property_obj = await property_service.get_property(property_id)
        if not property_obj:
            raise HTTPException(status_code=404, detail="Property not found")

        comparables = await property_service.find_comparables(
            property=property_obj,
            count=request.count,
            radius_miles=request.radius_miles,
            max_price_diff_pct=request.max_price_diff_pct
        )

        return ComparablesResponse(
            property_id=property_id,
            comparables=comparables,
            search_radius=request.radius_miles
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting comparables: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{property_id}", response_model=PropertyResponse)
async def update_property(property_id: str, request: PropertyUpdateRequest):
    """Update property user data."""
    try:
        updates = {}
        if request.user_notes is not None:
            updates['user_notes'] = request.user_notes
        if request.is_favorite is not None:
            updates['is_favorite'] = request.is_favorite

        success = await property_service.update_property(property_id, updates)
        if not success:
            raise HTTPException(status_code=404, detail="Property not found")

        property_obj = await property_service.get_property(property_id)
        flat_property = FlatPropertyResponse.from_property(property_obj)
        return PropertyResponse(property=flat_property)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating property: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{property_id}/refresh", response_model=PropertyResponse)
async def refresh_property(property_id: str):
    """Refresh property data by re-scraping."""
    try:
        property_obj = await property_service.refresh_property_data(property_id)
        if not property_obj:
            raise HTTPException(status_code=404, detail="Property not found or refresh failed")

        flat_property = FlatPropertyResponse.from_property(property_obj)
        return PropertyResponse(property=flat_property)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error refreshing property: {e}")
        raise HTTPException(status_code=500, detail=str(e))
