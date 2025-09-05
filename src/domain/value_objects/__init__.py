from dataclasses import dataclass
from typing import Optional
import re


@dataclass(frozen=True)
class CitizenId:
    """Value object for Citizen ID"""
    
    value: str
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid citizen ID: {self.value}")
    
    def is_valid(self) -> bool:
        """Validate citizen ID format (12 digits)"""
        if not self.value:
            return False
        
        if len(self.value) != 12:
            return False
            
        if not self.value.isdigit():
            return False
            
        return True
    
    def masked(self) -> str:
        """Return masked citizen ID showing only last 4 digits"""
        if len(self.value) >= 4:
            return "*" * (len(self.value) - 4) + self.value[-4:]
        return "*" * len(self.value)


@dataclass(frozen=True)
class MRZ:
    """Value object for Machine Readable Zone"""
    
    value: str
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid MRZ format: {self.value}")
    
    def is_valid(self) -> bool:
        """Validate MRZ format for Vietnamese ID"""
        if not self.value:
            return False
        
        # Basic MRZ format validation for Vietnamese ID
        # Format: IDVNM followed by document number and check digits
        pattern = r"^IDVNM[A-Z0-9<]{25,}$"
        return bool(re.match(pattern, self.value))


@dataclass(frozen=True)
class Base64Data:
    """Value object for Base64 encoded data"""
    
    value: str
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError("Invalid Base64 data")
    
    def is_valid(self) -> bool:
        """Validate Base64 format"""
        import base64
        try:
            if not self.value:
                return False
            # Check if it's valid Base64
            base64.b64decode(self.value, validate=True)
            return True
        except Exception:
            return False
    
    def decode(self) -> bytes:
        """Decode Base64 data to bytes"""
        import base64
        return base64.b64decode(self.value)


@dataclass(frozen=True)
class CorrelationId:
    """Value object for correlation ID"""
    
    value: str
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid correlation ID: {self.value}")
    
    def is_valid(self) -> bool:
        """Validate correlation ID format (UUID v4)"""
        import uuid
        try:
            uuid.UUID(self.value, version=4)
            return True
        except ValueError:
            return False
    
    @classmethod
    def generate(cls) -> 'CorrelationId':
        """Generate a new correlation ID"""
        import uuid
        return cls(str(uuid.uuid4()))


@dataclass(frozen=True)
class FaceMatchScore:
    """Value object for face matching score"""
    
    score: float
    threshold: float = 0.85
    
    def __post_init__(self):
        if not (0.0 <= self.score <= 1.0):
            raise ValueError("Face match score must be between 0.0 and 1.0")
        
        if not (0.0 <= self.threshold <= 1.0):
            raise ValueError("Face match threshold must be between 0.0 and 1.0")
    
    def is_match(self) -> bool:
        """Check if face match score exceeds threshold"""
        return self.score >= self.threshold
    
    def confidence_level(self) -> str:
        """Return confidence level description"""
        if self.score >= 0.95:
            return "Very High"
        elif self.score >= 0.85:
            return "High"
        elif self.score >= 0.70:
            return "Medium"
        elif self.score >= 0.50:
            return "Low"
        else:
            return "Very Low"
