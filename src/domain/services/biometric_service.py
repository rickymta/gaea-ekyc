"""
Domain service interface for biometric operations.
"""
from abc import ABC, abstractmethod
from typing import Optional, Tuple
import numpy as np


class BiometricService(ABC):
    """Abstract base class for biometric operations."""

    @abstractmethod
    async def extract_face_embedding(self, image_data: bytes) -> Optional[np.ndarray]:
        """
        Extract face embedding from image data.
        
        Args:
            image_data: Raw image bytes
            
        Returns:
            Face embedding vector or None if no face detected
        """
        pass

    @abstractmethod
    async def compare_faces(
        self, 
        embedding1: np.ndarray, 
        embedding2: np.ndarray,
        threshold: float = 0.85
    ) -> Tuple[float, bool]:
        """
        Compare two face embeddings.
        
        Args:
            embedding1: First face embedding
            embedding2: Second face embedding
            threshold: Similarity threshold (0.0 to 1.0)
            
        Returns:
            Tuple of (similarity_score, is_match)
        """
        pass

    @abstractmethod
    async def verify_face_match(
        self,
        chip_photo_data: bytes,
        selfie_data: bytes,
        threshold: float = 0.85
    ) -> Tuple[float, bool]:
        """
        End-to-end face verification between chip photo and selfie.
        
        Args:
            chip_photo_data: Photo from chip (JPEG2000 format)
            selfie_data: Selfie image data
            threshold: Similarity threshold
            
        Returns:
            Tuple of (similarity_score, is_verified)
        """
        pass
