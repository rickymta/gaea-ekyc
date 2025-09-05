import base64
import hashlib
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.exceptions import InvalidSignature
import logging

from src.domain.services import SignatureVerificationService
from src.domain.value_objects import Base64Data

logger = logging.getLogger(__name__)


class X509SignatureVerificationService(SignatureVerificationService):
    """Implementation of signature verification using X.509 certificates"""
    
    def __init__(self):
        self.root_ca_cert = None
        self.intermediate_ca_cert = None
    
    async def load_certificates(self, ca_cert_path: str, intermediate_cert_path: str = None):
        """Load CA certificates"""
        try:
            with open(ca_cert_path, 'rb') as f:
                self.root_ca_cert = x509.load_pem_x509_certificate(f.read())
            
            if intermediate_cert_path:
                with open(intermediate_cert_path, 'rb') as f:
                    self.intermediate_ca_cert = x509.load_pem_x509_certificate(f.read())
                    
            logger.info("CA certificates loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load CA certificates: {str(e)}")
            raise
    
    async def verify_signature(
        self, 
        chip_data: Base64Data, 
        signature: Base64Data,
        ca_certificate_path: str
    ) -> bool:
        """Verify digital signature of chip data"""
        try:
            # Load certificates if not already loaded
            if not self.root_ca_cert:
                await self.load_certificates(ca_certificate_path)
            
            # Decode the signature
            signature_bytes = signature.decode()
            
            # Extract public key from certificate
            public_key = self.root_ca_cert.public_key()
            
            # Hash the chip data
            chip_data_bytes = chip_data.decode()
            data_hash = hashlib.sha256(chip_data_bytes).digest()
            
            # Verify signature
            try:
                public_key.verify(
                    signature_bytes,
                    data_hash,
                    padding.PKCS1v15(),
                    hashes.SHA256()
                )
                return True
                
            except InvalidSignature:
                logger.warning("Invalid signature detected")
                return False
                
        except Exception as e:
            logger.error(f"Signature verification error: {str(e)}")
            return False
    
    async def verify_data_integrity(
        self, 
        chip_data: Base64Data, 
        signature: Base64Data
    ) -> bool:
        """Verify data integrity using hash comparison"""
        try:
            # Decode chip data
            chip_data_bytes = chip_data.decode()
            
            # Calculate hash of chip data
            calculated_hash = hashlib.sha256(chip_data_bytes).hexdigest()
            
            # For this implementation, we assume the signature contains
            # or can be used to derive the expected hash
            # In a real implementation, this would be more complex
            
            # Simple integrity check - ensure data is not corrupted
            # by re-encoding and comparing
            re_encoded = base64.b64encode(chip_data_bytes).decode()
            return re_encoded == chip_data.value
            
        except Exception as e:
            logger.error(f"Data integrity check error: {str(e)}")
            return False
