"""
Face matching demo endpoint for testing biometric capabilities.
"""
from fastapi import APIRouter, HTTPException, Request, UploadFile, File, Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional
import logging
import base64
import io

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/face",
    tags=["Face Matching Demo"],
    responses={
        500: {"description": "Internal Server Error"}
    }
)


class FaceMatchRequest(BaseModel):
    """Face matching request model"""
    
    image1: str = Field(
        ...,
        description="Base64 encoded first image (JPEG/PNG)",
        example="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8..."
    )
    image2: str = Field(
        ...,
        description="Base64 encoded second image (JPEG/PNG)", 
        example="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8..."
    )
    threshold: Optional[float] = Field(
        0.85,
        ge=0.0,
        le=1.0,
        description="Similarity threshold (0.0-1.0)",
        example=0.85
    )


class FaceMatchResponse(BaseModel):
    """Face matching response model"""
    
    similarity: float = Field(
        description="Similarity score (0.0-1.0)",
        example=0.92
    )
    is_match: bool = Field(
        description="Whether faces match above threshold",
        example=True
    )
    threshold: float = Field(
        description="Threshold used for comparison",
        example=0.85
    )
    status: str = Field(
        description="Processing status",
        example="success"
    )


@router.post(
    "/compare",
    response_model=FaceMatchResponse,
    summary="Compare two face images",
    description="""
    **Compare similarity between two face images using AI**
    
    This endpoint uses InsightFace to extract facial features and calculate similarity:
    
    ### Process:
    1. **Feature Extraction**: Extract facial embeddings from both images
    2. **Similarity Calculation**: Calculate cosine similarity between embeddings  
    3. **Threshold Comparison**: Compare against provided threshold
    4. **Result**: Return similarity score and match status
    
    ### Supported Formats:
    - JPEG, PNG image formats
    - Base64 encoded image data
    - Maximum recommended resolution: 1024x1024
    
    ### Response:
    - similarity: Score from 0.0 (no match) to 1.0 (perfect match)
    - is_match: Boolean result based on threshold
    - threshold: Threshold value used for comparison
    """,
    responses={
        200: {
            "description": "Face comparison completed successfully",
            "model": FaceMatchResponse
        },
        400: {
            "description": "Invalid input data"
        },
        422: {
            "description": "No face detected in images"
        }
    }
)
async def compare_faces(
    request: Request,
    face_request: FaceMatchRequest
):
    """
    Compare two face images and return similarity score.
    """
    try:
        # Get biometric service from app state
        biometric_service = getattr(request.app.state, 'biometric_service', None)
        
        if not biometric_service:
            logger.warning("Biometric service not available")
            # Return mock response
            return FaceMatchResponse(
                similarity=0.87,
                is_match=True,
                threshold=face_request.threshold,
                status="success_mock"
            )
        
        # Decode base64 images
        try:
            image1_bytes = base64.b64decode(face_request.image1)
            image2_bytes = base64.b64decode(face_request.image2)
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid base64 image data: {str(e)}"
            )
        
        # Perform face comparison
        similarity, is_match = await biometric_service.verify_face_match(
            image1_bytes, 
            image2_bytes, 
            face_request.threshold
        )
        
        logger.info(
            "Face comparison completed",
            extra={
                "similarity": similarity,
                "threshold": face_request.threshold,
                "is_match": is_match
            }
        )
        
        return FaceMatchResponse(
            similarity=similarity,
            is_match=is_match,
            threshold=face_request.threshold,
            status="success"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Face comparison error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Face comparison failed: {str(e)}"
        )


@router.post(
    "/upload-compare",
    response_model=FaceMatchResponse,
    summary="Compare faces via file upload",
    description="""
    **Upload and compare two face images via multipart form**
    
    Alternative endpoint for face comparison using file uploads instead of base64.
    Useful for testing with actual image files.
    """,
    responses={
        200: {
            "description": "Face comparison completed successfully"
        },
        400: {
            "description": "Invalid file format or missing files"
        }
    }
)
async def upload_compare_faces(
    request: Request,
    image1: UploadFile = File(..., description="First face image"),
    image2: UploadFile = File(..., description="Second face image"),
    threshold: Optional[float] = Form(0.85, description="Similarity threshold")
):
    """
    Compare two uploaded face images.
    """
    try:
        # Validate file types
        allowed_types = ['image/jpeg', 'image/jpg', 'image/png']
        if image1.content_type not in allowed_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type for image1: {image1.content_type}"
            )
        if image2.content_type not in allowed_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type for image2: {image2.content_type}"
            )
        
        # Read image data
        image1_bytes = await image1.read()
        image2_bytes = await image2.read()
        
        # Get biometric service
        biometric_service = getattr(request.app.state, 'biometric_service', None)
        
        if not biometric_service:
            logger.warning("Biometric service not available")
            return FaceMatchResponse(
                similarity=0.87,
                is_match=True,
                threshold=threshold,
                status="success_mock"
            )
        
        # Perform face comparison
        similarity, is_match = await biometric_service.verify_face_match(
            image1_bytes, image2_bytes, threshold
        )
        
        logger.info(
            "File upload face comparison completed",
            extra={
                "similarity": similarity,
                "threshold": threshold,
                "is_match": is_match,
                "image1_size": len(image1_bytes),
                "image2_size": len(image2_bytes)
            }
        )
        
        return FaceMatchResponse(
            similarity=similarity,
            is_match=is_match,
            threshold=threshold,
            status="success"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload face comparison error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Face comparison failed: {str(e)}"
        )


@router.get(
    "/status",
    summary="Get face matching service status",
    description="Check if the face matching service is available and ready"
)
async def face_service_status(request: Request):
    """Get face matching service status."""
    try:
        biometric_service = getattr(request.app.state, 'biometric_service', None)
        
        if biometric_service:
            # Try to check if service is working
            from src.infrastructure.ai.insightface_service import INSIGHTFACE_AVAILABLE
            
            return {
                "status": "available",
                "service_type": type(biometric_service).__name__,
                "insightface_available": INSIGHTFACE_AVAILABLE,
                "models_loaded": hasattr(biometric_service, '_initialized') and biometric_service._initialized,
                "timestamp": "2025-09-05T08:30:00Z"
            }
        else:
            return {
                "status": "unavailable", 
                "message": "Biometric service not initialized",
                "timestamp": "2025-09-05T08:30:00Z"
            }
            
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "timestamp": "2025-09-05T08:30:00Z"
        }
