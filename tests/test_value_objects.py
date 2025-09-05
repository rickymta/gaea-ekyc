import pytest
import base64
import uuid
from src.domain.value_objects import (
    CitizenId, MRZ, Base64Data, CorrelationId, FaceMatchScore
)


class TestCitizenId:
    """Test suite for CitizenId value object"""
    
    def test_valid_citizen_id(self):
        """Test creating a valid citizen ID"""
        
        citizen_id = CitizenId("012345678901")
        assert citizen_id.value == "012345678901"
        assert citizen_id.is_valid() == True
    
    def test_invalid_citizen_id_length(self):
        """Test invalid citizen ID length"""
        
        with pytest.raises(ValueError, match="Invalid citizen ID"):
            CitizenId("12345")  # Too short
        
        with pytest.raises(ValueError, match="Invalid citizen ID"):
            CitizenId("1234567890123")  # Too long
    
    def test_invalid_citizen_id_characters(self):
        """Test invalid citizen ID characters"""
        
        with pytest.raises(ValueError, match="Invalid citizen ID"):
            CitizenId("01234567890A")  # Contains letter
        
        with pytest.raises(ValueError, match="Invalid citizen ID"):
            CitizenId("012-345-678-90")  # Contains dashes
    
    def test_empty_citizen_id(self):
        """Test empty citizen ID"""
        
        with pytest.raises(ValueError, match="Invalid citizen ID"):
            CitizenId("")
    
    def test_masked_citizen_id(self):
        """Test citizen ID masking"""
        
        citizen_id = CitizenId("012345678901")
        masked = citizen_id.masked()
        
        assert masked == "********8901"
        assert len(masked) == 12
    
    def test_masked_short_citizen_id(self):
        """Test masking of short citizen ID (edge case)"""
        
        # This should not happen in practice due to validation
        # but testing the masking logic itself
        short_value = "123"
        
        # Create a mock object to test the masking logic
        class MockCitizenId:
            def __init__(self, value):
                self.value = value
            
            def masked(self):
                if len(self.value) >= 4:
                    return "*" * (len(self.value) - 4) + self.value[-4:]
                return "*" * len(self.value)
        
        mock_id = MockCitizenId(short_value)
        assert mock_id.masked() == "***"


class TestMRZ:
    """Test suite for MRZ value object"""
    
    def test_valid_mrz(self):
        """Test creating a valid MRZ"""
        
        mrz = MRZ("IDVNM012345678901<<<<<<<<<<<<<<<")
        assert mrz.value == "IDVNM012345678901<<<<<<<<<<<<<<<"
        assert mrz.is_valid() == True
    
    def test_invalid_mrz_format(self):
        """Test invalid MRZ format"""
        
        with pytest.raises(ValueError, match="Invalid MRZ format"):
            MRZ("PASSPORT012345678901")  # Wrong document type
        
        with pytest.raises(ValueError, match="Invalid MRZ format"):
            MRZ("IDUSA012345678901")  # Wrong country code
    
    def test_empty_mrz(self):
        """Test empty MRZ"""
        
        with pytest.raises(ValueError, match="Invalid MRZ format"):
            MRZ("")
    
    def test_short_mrz(self):
        """Test short MRZ"""
        
        with pytest.raises(ValueError, match="Invalid MRZ format"):
            MRZ("IDVNM123")  # Too short


class TestBase64Data:
    """Test suite for Base64Data value object"""
    
    def test_valid_base64_data(self):
        """Test creating valid Base64 data"""
        
        # Create valid base64 string
        original_data = b"Hello, World!"
        base64_string = base64.b64encode(original_data).decode('utf-8')
        
        base64_data = Base64Data(base64_string)
        assert base64_data.value == base64_string
        assert base64_data.is_valid() == True
    
    def test_decode_base64_data(self):
        """Test decoding Base64 data"""
        
        original_data = b"Hello, World!"
        base64_string = base64.b64encode(original_data).decode('utf-8')
        
        base64_data = Base64Data(base64_string)
        decoded = base64_data.decode()
        
        assert decoded == original_data
    
    def test_invalid_base64_data(self):
        """Test invalid Base64 data"""
        
        with pytest.raises(ValueError, match="Invalid Base64 data"):
            Base64Data("This is not base64!")
        
        with pytest.raises(ValueError, match="Invalid Base64 data"):
            Base64Data("SGVsbG8gV29ybGQ=!")  # Invalid character
    
    def test_empty_base64_data(self):
        """Test empty Base64 data"""
        
        with pytest.raises(ValueError, match="Invalid Base64 data"):
            Base64Data("")


class TestCorrelationId:
    """Test suite for CorrelationId value object"""
    
    def test_valid_correlation_id(self):
        """Test creating valid correlation ID"""
        
        uuid_string = str(uuid.uuid4())
        correlation_id = CorrelationId(uuid_string)
        
        assert correlation_id.value == uuid_string
        assert correlation_id.is_valid() == True
    
    def test_invalid_correlation_id(self):
        """Test invalid correlation ID"""
        
        with pytest.raises(ValueError, match="Invalid correlation ID"):
            CorrelationId("not-a-uuid")
        
        with pytest.raises(ValueError, match="Invalid correlation ID"):
            CorrelationId("12345678-1234-1234-1234-123456789012")  # Wrong format
    
    def test_generate_correlation_id(self):
        """Test generating new correlation ID"""
        
        correlation_id = CorrelationId.generate()
        
        assert correlation_id.is_valid() == True
        assert len(correlation_id.value) == 36  # UUID v4 length with dashes
    
    def test_multiple_generated_ids_are_different(self):
        """Test that multiple generated IDs are different"""
        
        id1 = CorrelationId.generate()
        id2 = CorrelationId.generate()
        
        assert id1.value != id2.value


class TestFaceMatchScore:
    """Test suite for FaceMatchScore value object"""
    
    def test_valid_face_match_score(self):
        """Test creating valid face match score"""
        
        score = FaceMatchScore(0.85, 0.80)
        
        assert score.score == 0.85
        assert score.threshold == 0.80
        assert score.is_match() == True
    
    def test_face_match_below_threshold(self):
        """Test face match score below threshold"""
        
        score = FaceMatchScore(0.75, 0.80)
        
        assert score.is_match() == False
    
    def test_face_match_at_threshold(self):
        """Test face match score at threshold"""
        
        score = FaceMatchScore(0.80, 0.80)
        
        assert score.is_match() == True
    
    def test_invalid_score_range(self):
        """Test invalid score range"""
        
        with pytest.raises(ValueError, match="Face match score must be between 0.0 and 1.0"):
            FaceMatchScore(-0.1, 0.80)
        
        with pytest.raises(ValueError, match="Face match score must be between 0.0 and 1.0"):
            FaceMatchScore(1.1, 0.80)
    
    def test_invalid_threshold_range(self):
        """Test invalid threshold range"""
        
        with pytest.raises(ValueError, match="Face match threshold must be between 0.0 and 1.0"):
            FaceMatchScore(0.85, -0.1)
        
        with pytest.raises(ValueError, match="Face match threshold must be between 0.0 and 1.0"):
            FaceMatchScore(0.85, 1.1)
    
    def test_confidence_levels(self):
        """Test confidence level descriptions"""
        
        very_high = FaceMatchScore(0.96, 0.85)
        assert very_high.confidence_level() == "Very High"
        
        high = FaceMatchScore(0.90, 0.85)
        assert high.confidence_level() == "High"
        
        medium = FaceMatchScore(0.75, 0.85)
        assert medium.confidence_level() == "Medium"
        
        low = FaceMatchScore(0.60, 0.85)
        assert low.confidence_level() == "Low"
        
        very_low = FaceMatchScore(0.40, 0.85)
        assert very_low.confidence_level() == "Very Low"
