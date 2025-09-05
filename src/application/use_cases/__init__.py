from typing import Optional
from datetime import datetime
import logging

from ..dto import KYCVerificationRequest, KYCVerificationResponse, ErrorResponse
from src.domain.entities import KYCRequest, KYCStatus, CitizenIdentity, VerificationResult
from src.domain.repositories import KYCRepository, VerificationResultRepository
from src.domain.services import (
    SignatureVerificationService,
    ChipDataExtractionService,
    GovernmentVerificationService,
    AuditService
)
from src.domain.services.biometric_service import BiometricService
from src.domain.value_objects import (
    CitizenId, 
    MRZ, 
    Base64Data, 
    CorrelationId,
    FaceMatchScore
)

logger = logging.getLogger(__name__)


class KYCVerificationUseCase:
    """Use case for KYC verification process"""
    
    def __init__(
        self,
        kyc_repository: KYCRepository,
        verification_result_repository: VerificationResultRepository,
        signature_service: SignatureVerificationService,
        chip_extraction_service: ChipDataExtractionService,
        biometric_service: BiometricService,
        government_service: GovernmentVerificationService,
        audit_service: AuditService,
        ca_cert_path: str,
        face_match_threshold: float = 0.85
    ):
        self.kyc_repository = kyc_repository
        self.verification_result_repository = verification_result_repository
        self.signature_service = signature_service
        self.chip_extraction_service = chip_extraction_service
        self.biometric_service = biometric_service
        self.government_service = government_service
        self.audit_service = audit_service
        self.ca_cert_path = ca_cert_path
        self.face_match_threshold = face_match_threshold
    
    async def execute(self, request: KYCVerificationRequest) -> KYCVerificationResponse:
        """Execute KYC verification process"""
        
        # Generate correlation ID if not provided
        correlation_id = CorrelationId(request.correlation_id) if request.correlation_id else CorrelationId.generate()
        
        try:
            # 1. Validate input data
            citizen_id = CitizenId(request.citizen_id)
            mrz = MRZ(request.mrz)
            chip_data = Base64Data(request.chip_data)
            signature = Base64Data(request.signature)
            selfie = Base64Data(request.selfie) if request.selfie else None
            
            # Log KYC request start
            await self.audit_service.log_kyc_request(
                correlation_id.value,
                citizen_id.masked(),
                "kyc_verification_started"
            )
            
            # 2. Verify digital signature
            signature_valid = await self.signature_service.verify_signature(
                chip_data, signature, self.ca_cert_path
            )
            
            if not signature_valid:
                await self.audit_service.log_security_event(
                    "signature_verification_failed",
                    {"citizen_id_masked": citizen_id.masked(), "correlation_id": correlation_id.value}
                )
                raise ValueError("Invalid digital signature")
            
            # 3. Verify data integrity
            integrity_valid = await self.signature_service.verify_data_integrity(
                chip_data, signature
            )
            
            if not integrity_valid:
                await self.audit_service.log_security_event(
                    "data_integrity_failed",
                    {"citizen_id_masked": citizen_id.masked(), "correlation_id": correlation_id.value}
                )
                raise ValueError("Data integrity check failed")
            
            # 4. Extract citizen data from chip
            citizen_identity = await self.chip_extraction_service.extract_citizen_data(chip_data)
            
            # Create KYC request entity
            kyc_request = KYCRequest(
                id=None,
                citizen_identity=citizen_identity,
                selfie=request.selfie,
                status=KYCStatus.PENDING,
                face_verified=False,
                government_verified=False,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
                correlation_id=correlation_id.value
            )
            
            # Save initial request
            kyc_request = await self.kyc_repository.save(kyc_request)
            
            # 5. Biometric verification (if selfie provided)
            face_similarity = None
            if selfie:
                try:
                    # Use configured threshold or request-specific threshold
                    threshold = request.face_threshold or self.face_match_threshold
                    
                    # Convert base64 data to bytes
                    chip_photo_bytes = chip_data.decode()  # Assuming chip contains photo
                    selfie_bytes = selfie.decode()
                    
                    # Perform face verification
                    similarity, is_verified = await self.biometric_service.verify_face_match(
                        chip_photo_bytes, selfie_bytes, threshold
                    )
                    
                    face_similarity = similarity
                    
                    if is_verified:
                        kyc_request.set_face_verification(True)
                        await self.audit_service.log_kyc_request(
                            correlation_id.value,
                            citizen_id.masked(),
                            "face_verification_passed",
                            {"similarity": similarity, "threshold": threshold}
                        )
                    else:
                        await self.audit_service.log_security_event(
                            "face_verification_failed",
                            {
                                "citizen_id_masked": citizen_id.masked(),
                                "correlation_id": correlation_id.value,
                                "similarity": similarity,
                                "threshold": threshold
                            }
                        )
                        # Return 403 Forbidden for face verification failure
                        raise ValueError("Face verification failed - similarity below threshold")
                        
                except Exception as e:
                    logger.error(f"Biometric verification error: {str(e)}")
                    # Re-raise for face verification failures
                    if "similarity below threshold" in str(e):
                        raise e
                    # Continue without face verification for other errors
                    pass
            
            # 6. Government verification (optional)
            try:
                gov_result = await self.government_service.verify_citizen_status(
                    citizen_identity.citizen_id,
                    citizen_identity.date_of_birth.strftime("%Y-%m-%d")
                )
                
                if gov_result.get("status") == "active":
                    kyc_request.set_government_verification(True)
                    await self.audit_service.log_kyc_request(
                        correlation_id.value,
                        citizen_id.masked(),
                        "government_verification_passed"
                    )
                    
            except Exception as e:
                logger.warning(f"Government verification not available: {str(e)}")
                # Continue without government verification
                pass
            
            # 7. Mark as verified and save
            kyc_request.mark_as_verified()
            kyc_request = await self.kyc_repository.save(kyc_request)
            
            # 8. Create and save verification result
            verification_result = VerificationResult(
                status=kyc_request.status,
                citizen_id=citizen_identity.citizen_id,
                name=citizen_identity.name,
                date_of_birth=citizen_identity.date_of_birth,
                gender=citizen_identity.gender,
                address=citizen_identity.address,
                photo=citizen_identity.photo,
                face_verified=kyc_request.face_verified,
                government_verified=kyc_request.government_verified,
                issued_by="Ministry of Public Security",
                last_updated=kyc_request.updated_at,
                correlation_id=correlation_id.value
            )
            
            await self.verification_result_repository.save(verification_result)
            
            # Log successful verification
            await self.audit_service.log_kyc_request(
                correlation_id.value,
                citizen_id.masked(),
                "kyc_verification_completed",
                {
                    "status": verification_result.status.value,
                    "face_verified": verification_result.face_verified,
                    "government_verified": verification_result.government_verified
                }
            )
            
            # Return response
            return KYCVerificationResponse(
                status=verification_result.status.value,
                citizen_id=verification_result.citizen_id,
                name=verification_result.name,
                dob=verification_result.date_of_birth.strftime("%Y-%m-%d"),
                gender=verification_result.gender.value,
                address=verification_result.address,
                photo=verification_result.photo,
                face_verified=verification_result.face_verified,
                face_similarity=face_similarity,
                government_verified=verification_result.government_verified,
                issued_by=verification_result.issued_by,
                last_updated=verification_result.last_updated.isoformat() + "Z",
                correlation_id=verification_result.correlation_id
            )
            
        except Exception as e:
            # Mark as rejected and log error
            await self.audit_service.log_security_event(
                "kyc_verification_error",
                {
                    "citizen_id_masked": citizen_id.masked() if 'citizen_id' in locals() else "unknown",
                    "correlation_id": correlation_id.value,
                    "error": str(e)
                }
            )
            
            # Re-raise the exception to be handled by the presentation layer
            raise e
