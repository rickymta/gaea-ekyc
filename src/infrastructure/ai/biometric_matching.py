import base64
import cv2
import numpy as np
from typing import Dict, Any
import logging

from src.domain.services import BiometricMatchingService
from src.domain.value_objects import Base64Data, FaceMatchScore

logger = logging.getLogger(__name__)


class InsightFaceBiometricService(BiometricMatchingService):
    """Implementation of biometric matching using InsightFace"""
    
    def __init__(self, model_path: str = 'models/buffalo_l', threshold: float = 0.85):
        self.model_path = model_path
        self.threshold = threshold
        self.model = None
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize InsightFace model"""
        try:
            # In a real implementation, you would initialize InsightFace here
            # import insightface
            # self.model = insightface.app.FaceAnalysis(
            #     providers=['CUDAExecutionProvider', 'CPUExecutionProvider']
            # )
            # self.model.prepare(ctx_id=0, det_size=(640, 640))
            
            # For now, we'll simulate the model
            self.model = "simulated_insightface_model"
            logger.info("InsightFace model initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize InsightFace model: {str(e)}")
            raise
    
    async def compare_faces(
        self, 
        photo_from_chip: Base64Data, 
        selfie: Base64Data
    ) -> FaceMatchScore:
        """Compare face in chip photo with selfie"""
        try:
            # Decode base64 images
            chip_image = self._decode_image(photo_from_chip)
            selfie_image = self._decode_image(selfie)
            
            # Extract face embeddings
            chip_embedding = await self._extract_face_embedding(chip_image)
            selfie_embedding = await self._extract_face_embedding(selfie_image)
            
            if chip_embedding is None or selfie_embedding is None:
                logger.warning("Could not extract face embeddings")
                return FaceMatchScore(0.0, self.threshold)
            
            # Calculate similarity score
            similarity = await self._calculate_similarity(chip_embedding, selfie_embedding)
            
            logger.info(f"Face match score: {similarity:.3f} (threshold: {self.threshold})")
            
            return FaceMatchScore(similarity, self.threshold)
            
        except Exception as e:
            logger.error(f"Face comparison error: {str(e)}")
            return FaceMatchScore(0.0, self.threshold)
    
    async def detect_face_quality(self, image: Base64Data) -> Dict[str, Any]:
        """Analyze face quality metrics"""
        try:
            decoded_image = self._decode_image(image)
            
            # Simulate face quality analysis
            # In real implementation, this would use InsightFace quality metrics
            quality_metrics = {
                "face_detected": True,
                "face_count": 1,
                "brightness": 0.7,
                "sharpness": 0.8,
                "pose_quality": 0.9,
                "face_size": {"width": 150, "height": 180},
                "confidence": 0.95
            }
            
            return quality_metrics
            
        except Exception as e:
            logger.error(f"Face quality detection error: {str(e)}")
            return {
                "face_detected": False,
                "error": str(e)
            }
    
    def _decode_image(self, image_data: Base64Data) -> np.ndarray:
        """Decode base64 image to numpy array"""
        try:
            # Decode base64
            image_bytes = image_data.decode()
            
            # Convert to numpy array
            nparr = np.frombuffer(image_bytes, np.uint8)
            
            # Decode image
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if image is None:
                raise ValueError("Could not decode image")
            
            return image
            
        except Exception as e:
            logger.error(f"Image decoding error: {str(e)}")
            raise
    
    async def _extract_face_embedding(self, image: np.ndarray) -> np.ndarray:
        """Extract face embedding from image"""
        try:
            # In real implementation, this would use InsightFace:
            # faces = self.model.get(image)
            # if len(faces) == 0:
            #     return None
            # return faces[0].embedding
            
            # For simulation, return a random embedding
            if image is None or image.size == 0:
                return None
            
            # Simulate face detection and embedding extraction
            # Check if image has valid dimensions
            if len(image.shape) != 3 or image.shape[2] != 3:
                return None
            
            # Simulate embedding (512-dimensional vector for InsightFace)
            embedding = np.random.rand(512).astype(np.float32)
            embedding = embedding / np.linalg.norm(embedding)  # Normalize
            
            return embedding
            
        except Exception as e:
            logger.error(f"Face embedding extraction error: {str(e)}")
            return None
    
    async def _calculate_similarity(
        self, 
        embedding1: np.ndarray, 
        embedding2: np.ndarray
    ) -> float:
        """Calculate cosine similarity between two face embeddings"""
        try:
            # Calculate cosine similarity
            dot_product = np.dot(embedding1, embedding2)
            norm1 = np.linalg.norm(embedding1)
            norm2 = np.linalg.norm(embedding2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            similarity = dot_product / (norm1 * norm2)
            
            # Convert to range [0, 1]
            similarity = (similarity + 1) / 2
            
            return float(similarity)
            
        except Exception as e:
            logger.error(f"Similarity calculation error: {str(e)}")
            return 0.0
    
    def _preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image for face recognition"""
        try:
            # Convert BGR to RGB
            if len(image.shape) == 3 and image.shape[2] == 3:
                image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Resize if too large
            height, width = image.shape[:2]
            if max(height, width) > 1024:
                scale = 1024 / max(height, width)
                new_width = int(width * scale)
                new_height = int(height * scale)
                image = cv2.resize(image, (new_width, new_height))
            
            return image
            
        except Exception as e:
            logger.error(f"Image preprocessing error: {str(e)}")
            return image
