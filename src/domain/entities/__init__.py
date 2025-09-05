from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from enum import Enum


class KYCStatus(Enum):
    PENDING = "pending"
    VERIFIED = "verified"
    REJECTED = "rejected"
    EXPIRED = "expired"


class Gender(Enum):
    MALE = "M"
    FEMALE = "F"
    OTHER = "O"


@dataclass(frozen=True)
class CitizenIdentity:
    """Domain entity representing a citizen's identity from CCCD chip"""
    
    citizen_id: str
    name: str
    date_of_birth: datetime
    gender: Gender
    address: str
    photo: str  # Base64 encoded image
    mrz: str  # Machine Readable Zone
    chip_data: str  # Raw chip data
    signature: str  # Digital signature
    
    def __post_init__(self):
        if len(self.citizen_id) != 12:
            raise ValueError("Citizen ID must be 12 digits")
        
        if not self.citizen_id.isdigit():
            raise ValueError("Citizen ID must contain only digits")


@dataclass
class KYCRequest:
    """Domain entity representing a KYC verification request"""
    
    id: Optional[str]
    citizen_identity: CitizenIdentity
    selfie: Optional[str]  # Base64 encoded selfie image
    status: KYCStatus
    face_verified: bool
    government_verified: bool
    created_at: datetime
    updated_at: datetime
    correlation_id: str
    
    def mark_as_verified(self) -> None:
        """Mark KYC request as verified"""
        self.status = KYCStatus.VERIFIED
        self.updated_at = datetime.utcnow()
    
    def mark_as_rejected(self) -> None:
        """Mark KYC request as rejected"""
        self.status = KYCStatus.REJECTED
        self.updated_at = datetime.utcnow()
    
    def set_face_verification(self, verified: bool) -> None:
        """Set face verification result"""
        self.face_verified = verified
        self.updated_at = datetime.utcnow()
    
    def set_government_verification(self, verified: bool) -> None:
        """Set government verification result"""
        self.government_verified = verified
        self.updated_at = datetime.utcnow()


@dataclass(frozen=True)
class VerificationResult:
    """Domain entity representing the final verification result"""
    
    status: KYCStatus
    citizen_id: str
    name: str
    date_of_birth: datetime
    gender: Gender
    address: str
    photo: str
    face_verified: bool
    government_verified: bool
    issued_by: str
    last_updated: datetime
    correlation_id: str
