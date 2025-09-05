from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class KYCVerificationRequest:
    """DTO for KYC verification request"""
    
    citizen_id: str
    mrz: str
    chip_data: str
    signature: str
    selfie: Optional[str] = None
    face_threshold: Optional[float] = 0.85
    correlation_id: Optional[str] = None


@dataclass
class KYCVerificationResponse:
    """DTO for KYC verification response"""
    
    status: str
    citizen_id: str
    name: str
    dob: str
    gender: str
    address: str
    photo: str
    face_verified: bool
    face_similarity: Optional[float]
    government_verified: bool
    issued_by: str
    last_updated: str
    correlation_id: str


@dataclass
class HealthCheckResponse:
    """DTO for health check response"""
    
    status: str
    timestamp: str
    version: str
    services: dict
    uptime: str


@dataclass
class ErrorResponse:
    """DTO for error response"""
    
    error: str
    message: str
    correlation_id: str
    timestamp: str
    details: Optional[dict] = None
