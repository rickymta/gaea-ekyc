from abc import ABC, abstractmethod
from typing import Optional, List
from ..entities import KYCRequest, VerificationResult


class KYCRepository(ABC):
    """Repository interface for KYC requests"""
    
    @abstractmethod
    async def save(self, kyc_request: KYCRequest) -> KYCRequest:
        """Save KYC request to persistence layer"""
        pass
    
    @abstractmethod
    async def find_by_id(self, request_id: str) -> Optional[KYCRequest]:
        """Find KYC request by ID"""
        pass
    
    @abstractmethod
    async def find_by_citizen_id(self, citizen_id: str) -> List[KYCRequest]:
        """Find KYC requests by citizen ID"""
        pass
    
    @abstractmethod
    async def find_by_correlation_id(self, correlation_id: str) -> Optional[KYCRequest]:
        """Find KYC request by correlation ID"""
        pass


class VerificationResultRepository(ABC):
    """Repository interface for verification results"""
    
    @abstractmethod
    async def save(self, result: VerificationResult) -> VerificationResult:
        """Save verification result"""
        pass
    
    @abstractmethod
    async def find_by_citizen_id(self, citizen_id: str) -> Optional[VerificationResult]:
        """Find latest verification result by citizen ID"""
        pass
