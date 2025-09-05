"""
Infrastructure implementation of biometric service using InsightFace.
"""
import asyncio
import logging
import numpy as np
from typing import Optional, Tuple
import cv2
from PIL import Image
import io
import os
from pathlib import Path

try:
    import insightface
    from insightface.app import FaceAnalysis
    from insightface.data import get_image as ins_get_image
    INSIGHTFACE_AVAILABLE = True
except ImportError:
    insightface = None
    FaceAnalysis = None
    INSIGHTFACE_AVAILABLE = False

from src.domain.services.biometric_service import BiometricService

logger = logging.getLogger(__name__)


class InsightFaceBiometricService(BiometricService):
    """InsightFace implementation of biometric service."""

    def __init__(self, model_name: str = "buffalo_l", providers=None):
        """
        Initialize InsightFace service.
        
        Args:
            model_name: InsightFace model name (default: buffalo_l)
            providers: ONNX Runtime providers
        """
        self.model_name = model_name
        self.providers = providers or ['CPUExecutionProvider']
        self.app = None
        self._initialized = False

    async def _initialize(self):
        """Initialize InsightFace model asynchronously."""
        if self._initialized or not INSIGHTFACE_AVAILABLE:
            return

        try:
            # Run initialization in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            self.app = await loop.run_in_executor(
                None, self._create_face_analysis
            )
            self._initialized = True
            logger.info(f"InsightFace initialized with model: {self.model_name}")
        except Exception as e:
            logger.error(f"Failed to initialize InsightFace: {e}")
            raise

    def _create_face_analysis(self):
        """Create FaceAnalysis instance."""
        if not INSIGHTFACE_AVAILABLE:
            raise RuntimeError("InsightFace not available")
            
        app = insightface.app.FaceAnalysis(
            name=self.model_name,
            providers=self.providers
        )
        app.prepare(ctx_id=0, det_size=(640, 640))
        return app

    async def _ensure_initialized(self):
        """Ensure the service is initialized."""
        if not self._initialized:
            await self._initialize()

    def _bytes_to_cv2_image(self, image_data: bytes) -> Optional[np.ndarray]:
        """Convert bytes to OpenCV image format."""
        try:
            # Try PIL first for better format support
            pil_image = Image.open(io.BytesIO(image_data))
            # Convert to RGB if necessary
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
            # Convert to OpenCV format (BGR)
            cv2_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
            return cv2_image
        except Exception as e:
            logger.error(f"Failed to convert image data: {e}")
            return None

    async def extract_face_embedding(self, image_data: bytes) -> Optional[np.ndarray]:
        """Extract face embedding from image data."""
        if not INSIGHTFACE_AVAILABLE:
            logger.error("InsightFace not available")
            return None

        await self._ensure_initialized()
        
        try:
            # Convert image data to OpenCV format
            img = self._bytes_to_cv2_image(image_data)
            if img is None:
                return None

            # Run face detection and embedding extraction in thread pool
            loop = asyncio.get_event_loop()
            faces = await loop.run_in_executor(
                None, self.app.get, img
            )

            if not faces:
                logger.warning("No face detected in image")
                return None

            # Use the first detected face (largest by default)
            face = faces[0]
            embedding = face.embedding
            
            # Normalize embedding
            embedding = embedding / np.linalg.norm(embedding)
            
            logger.debug(f"Extracted face embedding with shape: {embedding.shape}")
            return embedding

        except Exception as e:
            logger.error(f"Failed to extract face embedding: {e}")
            return None

    async def compare_faces(
        self, 
        embedding1: np.ndarray, 
        embedding2: np.ndarray,
        threshold: float = 0.85
    ) -> Tuple[float, bool]:
        """Compare two face embeddings using cosine similarity."""
        try:
            # Calculate cosine similarity
            similarity = np.dot(embedding1, embedding2) / (
                np.linalg.norm(embedding1) * np.linalg.norm(embedding2)
            )
            
            # Convert to percentage (0-100)
            similarity_score = float(similarity)
            is_match = similarity_score >= threshold
            
            logger.debug(
                f"Face comparison: similarity={similarity_score:.3f}, "
                f"threshold={threshold}, match={is_match}"
            )
            
            return similarity_score, is_match

        except Exception as e:
            logger.error(f"Failed to compare face embeddings: {e}")
            return 0.0, False

    async def verify_face_match(
        self,
        chip_photo_data: bytes,
        selfie_data: bytes,
        threshold: float = 0.85
    ) -> Tuple[float, bool]:
        """End-to-end face verification between chip photo and selfie."""
        try:
            logger.info("Starting face verification process")
            
            # Extract embeddings from both images
            chip_embedding = await self.extract_face_embedding(chip_photo_data)
            if chip_embedding is None:
                logger.warning("No face detected in chip photo")
                return 0.0, False

            selfie_embedding = await self.extract_face_embedding(selfie_data)
            if selfie_embedding is None:
                logger.warning("No face detected in selfie")
                return 0.0, False

            # Compare embeddings
            similarity, is_match = await self.compare_faces(
                chip_embedding, selfie_embedding, threshold
            )
            
            logger.info(
                f"Face verification completed: similarity={similarity:.3f}, "
                f"verified={is_match}"
            )
            
            return similarity, is_match

        except Exception as e:
            logger.error(f"Face verification failed: {e}")
            return 0.0, False


class MockBiometricService(BiometricService):
    """Mock implementation for testing when InsightFace is not available."""

    async def extract_face_embedding(self, image_data: bytes) -> Optional[np.ndarray]:
        """Mock face embedding extraction."""
        # Return a random normalized embedding
        embedding = np.random.randn(512)
        return embedding / np.linalg.norm(embedding)

    async def compare_faces(
        self, 
        embedding1: np.ndarray, 
        embedding2: np.ndarray,
        threshold: float = 0.85
    ) -> Tuple[float, bool]:
        """Mock face comparison."""
        # Simulate random similarity score
        similarity = np.random.uniform(0.7, 0.95)
        is_match = similarity >= threshold
        return similarity, is_match

    async def verify_face_match(
        self,
        chip_photo_data: bytes,
        selfie_data: bytes,
        threshold: float = 0.85
    ) -> Tuple[float, bool]:
        """Mock face verification."""
        # Simulate verification with random result
        similarity = np.random.uniform(0.75, 0.95)
        is_verified = similarity >= threshold
        return similarity, is_verified


def create_biometric_service() -> BiometricService:
    """Factory function to create biometric service."""
    if not INSIGHTFACE_AVAILABLE:
        logger.warning("InsightFace not available, using mock service")
        return MockBiometricService()
    
    return InsightFaceBiometricService()
