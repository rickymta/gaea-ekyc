from fastapi import APIRouter, HTTPException, Depends, Request, BackgroundTasks
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field, validator
from typing import Optional
import logging
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import Optional
import os

router = APIRouter()
security = HTTPBearer()

# Pydantic models for API
class KYCVerifyRequest(BaseModel):
    citizen_id: str = Field(..., min_length=12, max_length=12, description="12-digit citizen ID")
    mrz: str = Field(..., description="Machine Readable Zone from ID card")
    chip_data: str = Field(..., description="Base64 encoded chip data")
    signature: str = Field(..., description="Base64 encoded digital signature")
    selfie: Optional[str] = Field(None, description="Base64 encoded selfie image (optional)")

class KYCVerifyResponse(BaseModel):
    status: str
    citizen_id: str
    name: str
    dob: str
    gender: str
    address: str
    photo: str
    face_verified: bool
    government_verified: bool
    issued_by: str
    last_updated: str
    correlation_id: str

@router.post("/kyc/verify", response_model=KYCVerifyResponse)
async def verify_kyc(
    request: Request,
    kyc_request: KYCVerifyRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Verify KYC using CCCD chip data
    
    This endpoint processes Vietnamese Citizen Identity Card (CCCD) chip data
    and performs comprehensive verification including:
    - Digital signature validation
    - Data integrity checks
    - Biometric face matching (if selfie provided)
    - Government database verification (optional)
    
    Returns verified citizen information or error details.
    """
    
    try:
        # For demo purposes, create mock services
        # In production, these would be injected via dependency injection
        from src.infrastructure.security.signature_verification import X509SignatureVerificationService
        from src.infrastructure.security.chip_extraction import ICAOChipDataExtractionService
        from src.infrastructure.ai.biometric_matching import InsightFaceBiometricService
        from src.infrastructure.external.government_api import VietnameseGovernmentAPIService
        from src.infrastructure.monitoring.audit import StructlogAuditService
        from src.infrastructure.repositories.kyc_repository import InMemoryKYCRepository
        from src.infrastructure.repositories.verification_result_repository import InMemoryVerificationResultRepository
        from src.application.use_cases import KYCVerificationUseCase
        from src.application.dto import KYCVerificationRequest
        
        # Initialize services (in production, use dependency injection)
        kyc_repository = InMemoryKYCRepository()
        verification_result_repository = InMemoryVerificationResultRepository()
        signature_service = X509SignatureVerificationService()
        chip_extraction_service = ICAOChipDataExtractionService()
        biometric_service = InsightFaceBiometricService()
        
        # Government API service (optional)
        gov_api_url = os.environ.get("GOV_API_BASE_URL", "https://api.government.vn")
        gov_api_key = os.environ.get("GOV_API_KEY", "demo-key")
        
        async with VietnameseGovernmentAPIService(gov_api_url, gov_api_key) as government_service:
            audit_service = StructlogAuditService()
            
            # Create use case
            kyc_use_case = KYCVerificationUseCase(
                kyc_repository=kyc_repository,
                verification_result_repository=verification_result_repository,
                signature_service=signature_service,
                chip_extraction_service=chip_extraction_service,
                biometric_service=biometric_service,
                government_service=government_service,
                audit_service=audit_service,
                ca_cert_path=os.environ.get("CA_CERT_PATH", "config/certificates/root_ca.pem")
            )
            
            # Get correlation ID from request
            correlation_id = getattr(request.state, 'correlation_id', None)
            
            # Create DTO
            verification_request = KYCVerificationRequest(
                citizen_id=kyc_request.citizen_id,
                mrz=kyc_request.mrz,
                chip_data=kyc_request.chip_data,
                signature=kyc_request.signature,
                selfie=kyc_request.selfie,
                correlation_id=correlation_id
            )
            
            # Execute use case
            result = await kyc_use_case.execute(verification_request)
            
            return KYCVerifyResponse(**result.__dict__)
            
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/kyc/status/{correlation_id}")
async def get_kyc_status(
    correlation_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Get KYC verification status by correlation ID
    """
    # Implementation would query repository by correlation ID
    return {
        "correlation_id": correlation_id,
        "status": "completed",
        "message": "KYC verification completed successfully"
    }

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer()

# Pydantic models for request/response
class KYCRequest(BaseModel):
    """Request model for KYC verification"""
    
    citizen_id: str = Field(..., description="12-digit citizen ID", min_length=12, max_length=12)
    mrz: str = Field(..., description="Machine Readable Zone data", min_length=25)
    chip_data: str = Field(..., description="Base64 encoded chip data")
    signature: str = Field(..., description="Base64 encoded digital signature")
    selfie: Optional[str] = Field(None, description="Base64 encoded selfie image")
    
    @validator('citizen_id')
    def validate_citizen_id(cls, v):
        if not v.isdigit():
            raise ValueError('Citizen ID must contain only digits')
        return v
    
    @validator('mrz')
    def validate_mrz(cls, v):
        if not v.startswith('IDVNM'):
            raise ValueError('MRZ must start with IDVNM for Vietnamese ID')
        return v

class KYCResponse(BaseModel):
    """Response model for KYC verification"""
    
    status: str
    citizen_id: str
    name: str
    dob: str
    gender: str
    address: str
    photo: str
    face_verified: bool
    government_verified: bool
    issued_by: str
    last_updated: str
    correlation_id: str

# Dependency injection
async def get_kyc_use_case() -> KYCVerificationUseCase:
    """Get KYC verification use case with dependencies"""
    # In a real application, this would be configured with dependency injection
    # For now, we'll create a mock use case
    from src.infrastructure.security.signature_verification import X509SignatureVerificationService
    from src.infrastructure.security.chip_extraction import ICAOChipDataExtractionService
    from src.infrastructure.ai.biometric_matching import InsightFaceBiometricService
    from src.infrastructure.external.government_api import VietnameseGovernmentAPIService
    from src.infrastructure.monitoring.audit import StructlogAuditService
    from src.infrastructure.repositories.kyc_repository import InMemoryKYCRepository
    from src.infrastructure.repositories.verification_result_repository import InMemoryVerificationResultRepository
    
    # Mock dependencies
    kyc_repo = InMemoryKYCRepository()
    verification_repo = InMemoryVerificationResultRepository()
    signature_service = X509SignatureVerificationService()
    chip_service = ICAOChipDataExtractionService()
    biometric_service = InsightFaceBiometricService()
    
    # Government service would need actual config
    gov_service = VietnameseGovernmentAPIService(
        base_url="https://api.government.vn",
        api_key="mock-api-key"
    )
    
    audit_service = StructlogAuditService()
    
    return KYCVerificationUseCase(
        kyc_repository=kyc_repo,
        verification_result_repository=verification_repo,
        signature_service=signature_service,
        chip_extraction_service=chip_service,
        biometric_service=biometric_service,
        government_service=gov_service,
        audit_service=audit_service,
        ca_cert_path="config/certificates/root_ca.pem"
    )

async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """Verify JWT token"""
    # In a real application, this would verify the JWT token
    # For now, we'll just check if token exists
    if not credentials.credentials:
        raise HTTPException(status_code=401, detail="Missing authentication token")
    
    # Mock token validation
    if credentials.credentials == "invalid":
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    
    return credentials.credentials

@router.post("/kyc/verify", response_model=KYCResponse)
async def verify_kyc(
    request: KYCRequest,
    http_request: Request,
    background_tasks: BackgroundTasks,
    token: str = Depends(verify_token),
    kyc_use_case: KYCVerificationUseCase = Depends(get_kyc_use_case)
):
    """
    Verify KYC data from CCCD chip
    
    This endpoint processes KYC verification requests including:
    - Digital signature verification
    - Chip data extraction
    - Biometric face matching (if selfie provided)
    - Government database verification (optional)
    
    Returns verified citizen information if all checks pass.
    """
    
    try:
        # Get correlation ID from request state
        correlation_id = getattr(http_request.state, 'correlation_id', None)
        
        # Create use case request
        kyc_request = KYCVerificationRequest(
            citizen_id=request.citizen_id,
            mrz=request.mrz,
            chip_data=request.chip_data,
            signature=request.signature,
            selfie=request.selfie,
            correlation_id=correlation_id
        )
        
        # Execute KYC verification
        result = await kyc_use_case.execute(kyc_request)
        
        # Convert to response model
        response = KYCResponse(
            status=result.status,
            citizen_id=result.citizen_id,
            name=result.name,
            dob=result.dob,
            gender=result.gender,
            address=result.address,
            photo=result.photo,
            face_verified=result.face_verified,
            government_verified=result.government_verified,
            issued_by=result.issued_by,
            last_updated=result.last_updated,
            correlation_id=result.correlation_id
        )
        
        logger.info(
            "KYC verification completed successfully",
            citizen_id_masked=request.citizen_id[-4:],
            correlation_id=correlation_id,
            status=result.status
        )
        
        return response
        
    except ValueError as e:
        logger.warning(
            "KYC verification failed - validation error",
            error=str(e),
            correlation_id=correlation_id
        )
        raise HTTPException(status_code=422, detail=str(e))
        
    except Exception as e:
        logger.error(
            "KYC verification failed - internal error",
            error=str(e),
            correlation_id=correlation_id,
            exc_info=True
        )
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/kyc/status/{request_id}")
async def get_kyc_status(
    request_id: str,
    token: str = Depends(verify_token),
    kyc_use_case: KYCVerificationUseCase = Depends(get_kyc_use_case)
):
    """Get KYC verification status by request ID"""
    
    try:
        # In a real implementation, this would retrieve status from repository
        # For now, return mock status
        return {
            "request_id": request_id,
            "status": "completed",
            "created_at": datetime.utcnow().isoformat() + "Z",
            "updated_at": datetime.utcnow().isoformat() + "Z"
        }
        
    except Exception as e:
        logger.error(f"Error retrieving KYC status: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
