import pytest
from datetime import datetime
from src.domain.entities import CitizenIdentity, KYCRequest, KYCStatus, Gender, VerificationResult
from src.domain.value_objects import CitizenId, MRZ, Base64Data, CorrelationId, FaceMatchScore


class TestCitizenIdentity:
    """Test suite for CitizenIdentity entity"""
    
    def test_valid_citizen_identity_creation(self):
        """Test creating a valid citizen identity"""
        
        identity = CitizenIdentity(
            citizen_id="012345678901",
            name="Nguyen Van A",
            date_of_birth=datetime(1990, 1, 1),
            gender=Gender.MALE,
            address="Ha Noi, Viet Nam",
            photo="base64_encoded_photo",
            mrz="IDVNM012345678901<<<<<<<<<<<<<<<",
            chip_data="base64_encoded_chip_data",
            signature="base64_encoded_signature"
        )
        
        assert identity.citizen_id == "012345678901"
        assert identity.name == "Nguyen Van A"
        assert identity.gender == Gender.MALE
    
    def test_invalid_citizen_id_length(self):
        """Test citizen ID validation for invalid length"""
        
        with pytest.raises(ValueError, match="Citizen ID must be 12 digits"):
            CitizenIdentity(
                citizen_id="123456789",  # Too short
                name="Nguyen Van A",
                date_of_birth=datetime(1990, 1, 1),
                gender=Gender.MALE,
                address="Ha Noi, Viet Nam",
                photo="base64_encoded_photo",
                mrz="IDVNM012345678901<<<<<<<<<<<<<<<",
                chip_data="base64_encoded_chip_data",
                signature="base64_encoded_signature"
            )
    
    def test_invalid_citizen_id_characters(self):
        """Test citizen ID validation for invalid characters"""
        
        with pytest.raises(ValueError, match="Citizen ID must contain only digits"):
            CitizenIdentity(
                citizen_id="01234567890A",  # Contains letter
                name="Nguyen Van A",
                date_of_birth=datetime(1990, 1, 1),
                gender=Gender.MALE,
                address="Ha Noi, Viet Nam",
                photo="base64_encoded_photo",
                mrz="IDVNM012345678901<<<<<<<<<<<<<<<",
                chip_data="base64_encoded_chip_data",
                signature="base64_encoded_signature"
            )


class TestKYCRequest:
    """Test suite for KYCRequest entity"""
    
    def create_sample_citizen_identity(self) -> CitizenIdentity:
        """Helper method to create a sample citizen identity"""
        return CitizenIdentity(
            citizen_id="012345678901",
            name="Nguyen Van A",
            date_of_birth=datetime(1990, 1, 1),
            gender=Gender.MALE,
            address="Ha Noi, Viet Nam",
            photo="base64_encoded_photo",
            mrz="IDVNM012345678901<<<<<<<<<<<<<<<",
            chip_data="base64_encoded_chip_data",
            signature="base64_encoded_signature"
        )
    
    def test_kyc_request_creation(self):
        """Test creating a KYC request"""
        
        citizen_identity = self.create_sample_citizen_identity()
        correlation_id = "test-correlation-id"
        
        kyc_request = KYCRequest(
            id=None,
            citizen_identity=citizen_identity,
            selfie="base64_encoded_selfie",
            status=KYCStatus.PENDING,
            face_verified=False,
            government_verified=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            correlation_id=correlation_id
        )
        
        assert kyc_request.status == KYCStatus.PENDING
        assert kyc_request.face_verified == False
        assert kyc_request.government_verified == False
        assert kyc_request.correlation_id == correlation_id
    
    def test_mark_as_verified(self):
        """Test marking KYC request as verified"""
        
        citizen_identity = self.create_sample_citizen_identity()
        
        kyc_request = KYCRequest(
            id="test-id",
            citizen_identity=citizen_identity,
            selfie=None,
            status=KYCStatus.PENDING,
            face_verified=False,
            government_verified=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            correlation_id="test-correlation-id"
        )
        
        original_updated_at = kyc_request.updated_at
        
        # Mark as verified
        kyc_request.mark_as_verified()
        
        assert kyc_request.status == KYCStatus.VERIFIED
        assert kyc_request.updated_at > original_updated_at
    
    def test_mark_as_rejected(self):
        """Test marking KYC request as rejected"""
        
        citizen_identity = self.create_sample_citizen_identity()
        
        kyc_request = KYCRequest(
            id="test-id",
            citizen_identity=citizen_identity,
            selfie=None,
            status=KYCStatus.PENDING,
            face_verified=False,
            government_verified=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            correlation_id="test-correlation-id"
        )
        
        # Mark as rejected
        kyc_request.mark_as_rejected()
        
        assert kyc_request.status == KYCStatus.REJECTED
    
    def test_set_face_verification(self):
        """Test setting face verification result"""
        
        citizen_identity = self.create_sample_citizen_identity()
        
        kyc_request = KYCRequest(
            id="test-id",
            citizen_identity=citizen_identity,
            selfie=None,
            status=KYCStatus.PENDING,
            face_verified=False,
            government_verified=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            correlation_id="test-correlation-id"
        )
        
        # Set face verification
        kyc_request.set_face_verification(True)
        
        assert kyc_request.face_verified == True
    
    def test_set_government_verification(self):
        """Test setting government verification result"""
        
        citizen_identity = self.create_sample_citizen_identity()
        
        kyc_request = KYCRequest(
            id="test-id",
            citizen_identity=citizen_identity,
            selfie=None,
            status=KYCStatus.PENDING,
            face_verified=False,
            government_verified=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            correlation_id="test-correlation-id"
        )
        
        # Set government verification
        kyc_request.set_government_verification(True)
        
        assert kyc_request.government_verified == True


class TestVerificationResult:
    """Test suite for VerificationResult entity"""
    
    def test_verification_result_creation(self):
        """Test creating a verification result"""
        
        result = VerificationResult(
            status=KYCStatus.VERIFIED,
            citizen_id="012345678901",
            name="Nguyen Van A",
            date_of_birth=datetime(1990, 1, 1),
            gender=Gender.MALE,
            address="Ha Noi, Viet Nam",
            photo="base64_encoded_photo",
            face_verified=True,
            government_verified=True,
            issued_by="Ministry of Public Security",
            last_updated=datetime.utcnow(),
            correlation_id="test-correlation-id"
        )
        
        assert result.status == KYCStatus.VERIFIED
        assert result.citizen_id == "012345678901"
        assert result.face_verified == True
        assert result.government_verified == True
        assert result.issued_by == "Ministry of Public Security"
