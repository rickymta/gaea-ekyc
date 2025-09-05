from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from ..entities import CitizenIdentity
from ..value_objects import Base64Data, FaceMatchScore


class SignatureVerificationService(ABC):
    """Domain service for digital signature verification"""
    
    @abstractmethod
    async def verify_signature(
        self, 
        chip_data: Base64Data, 
        signature: Base64Data,
        ca_certificate_path: str
    ) -> bool:
        """Verify digital signature of chip data"""
        pass
    
    @abstractmethod
    async def verify_data_integrity(
        self, 
        chip_data: Base64Data, 
        signature: Base64Data
    ) -> bool:
        """Verify data integrity using hash comparison"""
        pass


class ChipDataExtractionService(ABC):
    """Domain service for extracting data from CCCD chip"""
    
    @abstractmethod
    async def extract_citizen_data(self, chip_data: Base64Data) -> CitizenIdentity:
        """Extract citizen information from chip data"""
        pass
    
    @abstractmethod
    async def validate_chip_format(self, chip_data: Base64Data) -> bool:
        """Validate chip data format (ICAO LDS/ASN.1)"""
        pass


class BiometricMatchingService(ABC):
    """Domain service for biometric face matching"""
    
    @abstractmethod
    async def compare_faces(
        self, 
        photo_from_chip: Base64Data, 
        selfie: Base64Data
    ) -> FaceMatchScore:
        """Compare face in chip photo with selfie"""
        pass
    
    @abstractmethod
    async def detect_face_quality(self, image: Base64Data) -> Dict[str, Any]:
        """Analyze face quality metrics"""
        pass


class GovernmentVerificationService(ABC):
    """Domain service for government database verification"""
    
    @abstractmethod
    async def verify_citizen_status(
        self, 
        citizen_id: str, 
        date_of_birth: str
    ) -> Dict[str, Any]:
        """Verify citizen status with government database"""
        pass
    
    @abstractmethod
    async def check_blacklist(self, citizen_id: str) -> bool:
        """Check if citizen ID is in blacklist"""
        pass


class EncryptionService(ABC):
    """Domain service for data encryption/decryption"""
    
    @abstractmethod
    async def encrypt_sensitive_data(self, data: str) -> str:
        """Encrypt sensitive data using AES-256"""
        pass
    
    @abstractmethod
    async def decrypt_sensitive_data(self, encrypted_data: str) -> str:
        """Decrypt sensitive data"""
        pass
    
    @abstractmethod
    async def hash_data(self, data: str) -> str:
        """Create hash of data for integrity check"""
        pass


class AuditService(ABC):
    """Domain service for audit logging"""
    
    @abstractmethod
    async def log_kyc_request(
        self, 
        correlation_id: str, 
        citizen_id_masked: str, 
        action: str, 
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log KYC request activity"""
        pass
    
    @abstractmethod
    async def log_security_event(
        self, 
        event_type: str, 
        details: Dict[str, Any]
    ) -> None:
        """Log security-related events"""
        pass
