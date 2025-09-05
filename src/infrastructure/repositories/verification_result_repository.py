from typing import Optional, Dict
from datetime import datetime

from src.domain.repositories import VerificationResultRepository
from src.domain.entities import VerificationResult


class InMemoryVerificationResultRepository(VerificationResultRepository):
    """In-memory implementation of verification result repository"""
    
    def __init__(self):
        self._storage: Dict[str, VerificationResult] = {}
        self._by_citizen_id: Dict[str, str] = {}
    
    async def save(self, result: VerificationResult) -> VerificationResult:
        """Save verification result to memory storage"""
        
        # Use correlation_id as primary key
        self._storage[result.correlation_id] = result
        
        # Index by citizen ID (keep only latest)
        self._by_citizen_id[result.citizen_id] = result.correlation_id
        
        return result
    
    async def find_by_citizen_id(self, citizen_id: str) -> Optional[VerificationResult]:
        """Find latest verification result by citizen ID"""
        correlation_id = self._by_citizen_id.get(citizen_id)
        if correlation_id:
            return self._storage.get(correlation_id)
        return None
    
    async def find_by_correlation_id(self, correlation_id: str) -> Optional[VerificationResult]:
        """Find verification result by correlation ID"""
        return self._storage.get(correlation_id)
    
    async def list_all(self) -> list[VerificationResult]:
        """List all verification results"""
        return list(self._storage.values())
    
    async def delete_by_correlation_id(self, correlation_id: str) -> bool:
        """Delete verification result by correlation ID"""
        if correlation_id in self._storage:
            result = self._storage[correlation_id]
            
            # Remove from storage
            del self._storage[correlation_id]
            
            # Remove from citizen ID index
            if result.citizen_id in self._by_citizen_id:
                if self._by_citizen_id[result.citizen_id] == correlation_id:
                    del self._by_citizen_id[result.citizen_id]
            
            return True
        
        return False
    
    async def count(self) -> int:
        """Count total verification results"""
        return len(self._storage)
    
    async def clear(self) -> None:
        """Clear all data (for testing)"""
        self._storage.clear()
        self._by_citizen_id.clear()
