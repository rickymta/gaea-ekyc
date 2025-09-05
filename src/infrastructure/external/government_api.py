import aiohttp
import asyncio
from typing import Dict, Any
import logging

from src.domain.services import GovernmentVerificationService

logger = logging.getLogger(__name__)


class VietnameseGovernmentAPIService(GovernmentVerificationService):
    """Implementation of government verification service for Vietnamese authorities"""
    
    def __init__(
        self, 
        base_url: str,
        api_key: str,
        timeout: int = 30
    ):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.timeout = timeout
        self.session = None
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=self.timeout)
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def verify_citizen_status(
        self, 
        citizen_id: str, 
        date_of_birth: str
    ) -> Dict[str, Any]:
        """Verify citizen status with government database"""
        try:
            # Prepare request data
            payload = {
                "citizen_id": citizen_id,
                "date_of_birth": date_of_birth,
                "verification_type": "kyc"
            }
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "X-API-Version": "v1"
            }
            
            # Make API call to government service
            if not self.session:
                self.session = aiohttp.ClientSession(
                    timeout=aiohttp.ClientTimeout(total=self.timeout)
                )
            
            async with self.session.post(
                f"{self.base_url}/api/v1/citizen/verify",
                json=payload,
                headers=headers
            ) as response:
                
                if response.status == 200:
                    result = await response.json()
                    
                    logger.info(f"Government verification successful for citizen ID: {citizen_id[-4:]}")
                    
                    return {
                        "status": result.get("status", "unknown"),
                        "valid": result.get("valid", False),
                        "issued_date": result.get("issued_date"),
                        "expiry_date": result.get("expiry_date"),
                        "verification_timestamp": result.get("timestamp")
                    }
                
                elif response.status == 404:
                    logger.warning(f"Citizen not found in government database: {citizen_id[-4:]}")
                    return {
                        "status": "not_found",
                        "valid": False,
                        "error": "Citizen not found in database"
                    }
                
                elif response.status == 403:
                    logger.error("Unauthorized access to government API")
                    return {
                        "status": "unauthorized",
                        "valid": False,
                        "error": "Unauthorized API access"
                    }
                
                else:
                    error_text = await response.text()
                    logger.error(f"Government API error: {response.status} - {error_text}")
                    return {
                        "status": "error",
                        "valid": False,
                        "error": f"API error: {response.status}"
                    }
                    
        except asyncio.TimeoutError:
            logger.error("Government API timeout")
            return {
                "status": "timeout",
                "valid": False,
                "error": "Government API timeout"
            }
            
        except aiohttp.ClientError as e:
            logger.error(f"Government API client error: {str(e)}")
            return {
                "status": "client_error",
                "valid": False,
                "error": f"Client error: {str(e)}"
            }
            
        except Exception as e:
            logger.error(f"Unexpected error in government verification: {str(e)}")
            return {
                "status": "error",
                "valid": False,
                "error": f"Unexpected error: {str(e)}"
            }
    
    async def check_blacklist(self, citizen_id: str) -> bool:
        """Check if citizen ID is in blacklist"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            if not self.session:
                self.session = aiohttp.ClientSession(
                    timeout=aiohttp.ClientTimeout(total=self.timeout)
                )
            
            async with self.session.get(
                f"{self.base_url}/api/v1/blacklist/check/{citizen_id}",
                headers=headers
            ) as response:
                
                if response.status == 200:
                    result = await response.json()
                    is_blacklisted = result.get("blacklisted", False)
                    
                    if is_blacklisted:
                        logger.warning(f"Citizen ID found in blacklist: {citizen_id[-4:]}")
                    
                    return is_blacklisted
                
                elif response.status == 404:
                    # Not found in blacklist means not blacklisted
                    return False
                
                else:
                    logger.error(f"Blacklist check API error: {response.status}")
                    # In case of error, assume not blacklisted to avoid false positives
                    return False
                    
        except Exception as e:
            logger.error(f"Blacklist check error: {str(e)}")
            # In case of error, assume not blacklisted
            return False
    
    async def get_citizen_details(self, citizen_id: str) -> Dict[str, Any]:
        """Get detailed citizen information (if authorized)"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            if not self.session:
                self.session = aiohttp.ClientSession(
                    timeout=aiohttp.ClientTimeout(total=self.timeout)
                )
            
            async with self.session.get(
                f"{self.base_url}/api/v1/citizen/{citizen_id}",
                headers=headers
            ) as response:
                
                if response.status == 200:
                    result = await response.json()
                    logger.info(f"Retrieved citizen details for ID: {citizen_id[-4:]}")
                    return result
                
                elif response.status == 404:
                    return {"error": "Citizen not found"}
                
                elif response.status == 403:
                    return {"error": "Unauthorized access"}
                
                else:
                    return {"error": f"API error: {response.status}"}
                    
        except Exception as e:
            logger.error(f"Error retrieving citizen details: {str(e)}")
            return {"error": str(e)}
