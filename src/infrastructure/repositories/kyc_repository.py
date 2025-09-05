from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid

from src.domain.repositories import KYCRepository
from src.domain.entities import KYCRequest


class InMemoryKYCRepository(KYCRepository):
    """In-memory implementation of KYC repository for development/testing"""
    
    def __init__(self):
        self._storage: Dict[str, KYCRequest] = {}
        self._by_citizen_id: Dict[str, List[str]] = {}
        self._by_correlation_id: Dict[str, str] = {}
    
    async def save(self, kyc_request: KYCRequest) -> KYCRequest:
        """Save KYC request to memory storage"""
        
        # Generate ID if not exists
        if not kyc_request.id:
            kyc_request.id = str(uuid.uuid4())
        
        # Update timestamp
        kyc_request.updated_at = datetime.utcnow()
        
        # Store request
        self._storage[kyc_request.id] = kyc_request
        
        # Index by citizen ID
        citizen_id = kyc_request.citizen_identity.citizen_id
        if citizen_id not in self._by_citizen_id:
            self._by_citizen_id[citizen_id] = []
        self._by_citizen_id[citizen_id].append(kyc_request.id)
        
        # Index by correlation ID
        self._by_correlation_id[kyc_request.correlation_id] = kyc_request.id
        
        return kyc_request
    
    async def find_by_id(self, request_id: str) -> Optional[KYCRequest]:
        """Find KYC request by ID"""
        return self._storage.get(request_id)
    
    async def find_by_citizen_id(self, citizen_id: str) -> List[KYCRequest]:
        """Find KYC requests by citizen ID"""
        request_ids = self._by_citizen_id.get(citizen_id, [])
        return [self._storage[req_id] for req_id in request_ids if req_id in self._storage]
    
    async def find_by_correlation_id(self, correlation_id: str) -> Optional[KYCRequest]:
        """Find KYC request by correlation ID"""
        request_id = self._by_correlation_id.get(correlation_id)
        if request_id:
            return self._storage.get(request_id)
        return None
    
    async def list_all(self) -> List[KYCRequest]:
        """List all KYC requests (for testing/admin purposes)"""
        return list(self._storage.values())
    
    async def delete_by_id(self, request_id: str) -> bool:
        """Delete KYC request by ID"""
        if request_id in self._storage:
            kyc_request = self._storage[request_id]
            
            # Remove from storage
            del self._storage[request_id]
            
            # Remove from indexes
            citizen_id = kyc_request.citizen_identity.citizen_id
            if citizen_id in self._by_citizen_id:
                self._by_citizen_id[citizen_id].remove(request_id)
                if not self._by_citizen_id[citizen_id]:
                    del self._by_citizen_id[citizen_id]
            
            if kyc_request.correlation_id in self._by_correlation_id:
                del self._by_correlation_id[kyc_request.correlation_id]
            
            return True
        
        return False
    
    async def count(self) -> int:
        """Count total KYC requests"""
        return len(self._storage)
    
    async def clear(self) -> None:
        """Clear all data (for testing)"""
        self._storage.clear()
        self._by_citizen_id.clear()
        self._by_correlation_id.clear()
