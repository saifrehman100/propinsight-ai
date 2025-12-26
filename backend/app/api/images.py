"""Image analysis API endpoints."""

import logging
from fastapi import APIRouter, HTTPException
from app.schemas.property import (
    PropertyImageAnalysisRequest,
    PropertyImageAnalysisResponse
)
from app.services.image_analysis import image_analysis_service
from app.services.property_service import property_service

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/analyze", response_model=PropertyImageAnalysisResponse)
async def analyze_image(request: PropertyImageAnalysisRequest):
    """Analyze a property image using AI."""
    try:
        # Get property context if provided
        context = ""
        if request.property_id:
            property_obj = await property_service.get_property(request.property_id)
            if property_obj:
                context = f"Property at {property_obj.address.full_address}"

        # Analyze image
        result = await image_analysis_service.analyze_image(
            image_url=request.image_url,
            property_context=context
        )

        return PropertyImageAnalysisResponse(**result)

    except Exception as e:
        logger.error(f"Error analyzing image: {e}")
        raise HTTPException(status_code=500, detail=str(e))
