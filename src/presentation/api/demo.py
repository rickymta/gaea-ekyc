from fastapi import APIRouter, status
from pydantic import BaseModel, Field
from typing import Dict, Any, List
from datetime import datetime

router = APIRouter(
    prefix="/demo",
    tags=["Demo"],
    responses={
        200: {"description": "Success"}
    }
)

class DemoKYCRequest(BaseModel):
    """Demo KYC request with sample data"""
    citizen_id: str = Field(
        default="012345678901",
        description="Sample citizen ID"
    )
    mrz: str = Field(
        default="IDVNM012345678901<<<<<<<<<<<<<<<<",
        description="Sample MRZ"
    )
    chip_data: str = Field(
        default="MIIDXTCCAkWgAwIBAgIJAKoK/heBjcOuMA0GCSqGSIb3DQEBBQUAMEUxCzAJBgNV...",
        description="Sample chip data (Base64)"
    )
    signature: str = Field(
        default="MEYCIQDh7+2JKjK8fN9AoL7QXPeAa8TcF5TvH4H5rHjHjH+CAwIhAOzH5+H5H5H5...",
        description="Sample signature (Base64)"
    )
    selfie: str = Field(
        default="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8...",
        description="Sample selfie image (Base64)"
    )

class ApiExample(BaseModel):
    """API usage example"""
    title: str = Field(description="Example title")
    description: str = Field(description="Example description")
    method: str = Field(description="HTTP method")
    endpoint: str = Field(description="API endpoint")
    headers: Dict[str, str] = Field(description="Required headers")
    request_body: Dict[str, Any] = Field(description="Sample request body")
    response_body: Dict[str, Any] = Field(description="Sample response body")

@router.get(
    "/sample-request",
    response_model=DemoKYCRequest,
    summary="Get sample KYC request data",
    description="""
    **Get sample KYC request data for testing**
    
    Returns properly formatted sample data that can be used to test the KYC verification endpoint.
    All data is mock/demo data and not from real citizens.
    
    ### Usage:
    1. Get sample data from this endpoint
    2. Modify as needed for your tests
    3. Use with `/api/v1/kyc/verify` endpoint
    """,
    status_code=status.HTTP_200_OK
)
async def get_sample_request():
    """Get sample KYC request data"""
    return DemoKYCRequest()

@router.get(
    "/api-examples",
    response_model=List[ApiExample],
    summary="Get API usage examples",
    description="""
    **Get comprehensive API usage examples**
    
    Provides detailed examples showing how to use all API endpoints including:
    - Request formatting
    - Required headers
    - Authentication
    - Sample responses
    - Error handling
    """,
    status_code=status.HTTP_200_OK
)
async def get_api_examples():
    """Get API usage examples"""
    
    examples = [
        ApiExample(
            title="KYC Verification",
            description="Verify Vietnamese CCCD with chip data",
            method="POST",
            endpoint="/api/v1/kyc/verify",
            headers={
                "Authorization": "Bearer <your-jwt-token>",
                "Content-Type": "application/json",
                "X-Correlation-ID": "550e8400-e29b-41d4-a716-446655440000"
            },
            request_body={
                "citizen_id": "012345678901",
                "mrz": "IDVNM012345678901<<<<<<<<<<<<<<<<",
                "chip_data": "MIIDXTCCAkWgAwIBAgIJAKoK/heBjcOuMA0GCSqGSIb3DQEBBQUAMEUxCzAJBgNV...",
                "signature": "MEYCIQDh7+2JKjK8fN9AoL7QXPeAa8TcF5TvH4H5rHjHjH+CAwIhAOzH5+H5H5H5...",
                "selfie": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8..."
            },
            response_body={
                "status": "verified",
                "citizen_id": "012345678901",
                "name": "Nguyen Van A",
                "dob": "1990-01-01",
                "gender": "M",
                "address": "Ha Noi, Viet Nam",
                "photo": "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD...",
                "face_verified": True,
                "government_verified": True,
                "issued_by": "Ministry of Public Security",
                "last_updated": "2025-09-05T08:30:00Z",
                "correlation_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        ),
        ApiExample(
            title="Check KYC Status",
            description="Get verification status by correlation ID",
            method="GET",
            endpoint="/api/v1/kyc/status/{correlation_id}",
            headers={
                "Authorization": "Bearer <your-jwt-token>"
            },
            request_body={},
            response_body={
                "correlation_id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "completed",
                "message": "KYC verification completed successfully",
                "timestamp": "2025-09-05T08:30:00Z"
            }
        ),
        ApiExample(
            title="Health Check",
            description="Check service health and dependencies",
            method="GET",
            endpoint="/health",
            headers={},
            request_body={},
            response_body={
                "status": "healthy",
                "timestamp": "2025-09-05T08:30:00Z",
                "version": "1.0.0",
                "uptime": "2d 5h 30m",
                "response_time_ms": 45.67,
                "system": {
                    "cpu_percent": 25.5,
                    "memory": {
                        "total": 8589934592,
                        "available": 4294967296,
                        "percent": 50.0
                    },
                    "disk": {
                        "total": 1099511627776,
                        "free": 549755813888,
                        "percent": 50.0
                    }
                },
                "services": {
                    "database": True,
                    "redis": True,
                    "ai_models": True,
                    "certificates": True,
                    "government_api": True
                }
            }
        )
    ]
    
    return examples

@router.get(
    "/curl-examples",
    summary="Get cURL command examples",
    description="""
    **Get cURL command examples for API testing**
    
    Provides ready-to-use cURL commands for testing all API endpoints.
    Replace placeholder values with your actual data.
    """,
    response_model=Dict[str, str],
    status_code=status.HTTP_200_OK
)
async def get_curl_examples():
    """Get cURL command examples"""
    
    base_url = "http://127.0.0.1:8000"
    
    examples = {
        "kyc_verification": f'''curl -X POST "{base_url}/api/v1/kyc/verify" \\
     -H "Authorization: Bearer YOUR_JWT_TOKEN" \\
     -H "Content-Type: application/json" \\
     -H "X-Correlation-ID: $(uuidgen)" \\
     -d '{{
       "citizen_id": "012345678901",
       "mrz": "IDVNM012345678901<<<<<<<<<<<<<<<<",
       "chip_data": "MIIDXTCCAkWgAwIBAgIJAKoK/heBjcOuMA0GCSqGSIb3DQEBBQUAMEUxCzAJBgNV...",
       "signature": "MEYCIQDh7+2JKjK8fN9AoL7QXPeAa8TcF5TvH4H5rHjHjH+CAwIhAOzH5+H5H5H5...",
       "selfie": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8..."
     }}' ''',
        
        "kyc_status": f'''curl -X GET "{base_url}/api/v1/kyc/status/550e8400-e29b-41d4-a716-446655440000" \\
     -H "Authorization: Bearer YOUR_JWT_TOKEN"''',
        
        "health_check": f'''curl -X GET "{base_url}/health"''',
        
        "liveness_probe": f'''curl -X GET "{base_url}/health/live"''',
        
        "readiness_probe": f'''curl -X GET "{base_url}/health/ready"''',
        
        "sample_data": f'''curl -X GET "{base_url}/api/v1/demo/sample-request"'''
    }
    
    return examples
