from typing import Dict, Any, Optional
from datetime import datetime
import logging
import json

from src.domain.services import AuditService

logger = logging.getLogger(__name__)


class StructlogAuditService(AuditService):
    """Audit service implementation using structured logging"""
    
    def __init__(self):
        # Configure audit logger
        self.audit_logger = logging.getLogger("audit")
        self.security_logger = logging.getLogger("security")
    
    async def log_kyc_request(
        self, 
        correlation_id: str, 
        citizen_id_masked: str, 
        action: str, 
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log KYC request activity"""
        
        audit_data = {
            "event_type": "kyc_request",
            "action": action,
            "correlation_id": correlation_id,
            "citizen_id_masked": citizen_id_masked,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "metadata": metadata or {}
        }
        
        self.audit_logger.info(
            f"KYC Request: {action}",
            extra=audit_data
        )
    
    async def log_security_event(
        self, 
        event_type: str, 
        details: Dict[str, Any]
    ) -> None:
        """Log security-related events"""
        
        security_data = {
            "event_type": "security_event",
            "security_event_type": event_type,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "details": details
        }
        
        self.security_logger.warning(
            f"Security Event: {event_type}",
            extra=security_data
        )
    
    async def log_access_event(
        self,
        user_id: str,
        action: str,
        resource: str,
        ip_address: str,
        user_agent: str,
        success: bool,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log access events"""
        
        access_data = {
            "event_type": "access",
            "user_id": user_id,
            "action": action,
            "resource": resource,
            "ip_address": ip_address,
            "user_agent": user_agent,
            "success": success,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "metadata": metadata or {}
        }
        
        level = "info" if success else "warning"
        getattr(self.audit_logger, level)(
            f"Access: {action} on {resource}",
            extra=access_data
        )
    
    async def log_data_processing_event(
        self,
        correlation_id: str,
        data_type: str,
        operation: str,
        success: bool,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log data processing events"""
        
        processing_data = {
            "event_type": "data_processing",
            "correlation_id": correlation_id,
            "data_type": data_type,
            "operation": operation,
            "success": success,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "metadata": metadata or {}
        }
        
        level = "info" if success else "error"
        getattr(self.audit_logger, level)(
            f"Data Processing: {operation} on {data_type}",
            extra=processing_data
        )
    
    async def log_compliance_event(
        self,
        correlation_id: str,
        compliance_type: str,
        result: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log compliance-related events"""
        
        compliance_data = {
            "event_type": "compliance",
            "correlation_id": correlation_id,
            "compliance_type": compliance_type,
            "result": result,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "metadata": metadata or {}
        }
        
        self.audit_logger.info(
            f"Compliance: {compliance_type} - {result}",
            extra=compliance_data
        )


class FileAuditService(AuditService):
    """Audit service implementation using file-based logging"""
    
    def __init__(self, audit_file_path: str = "logs/audit.log"):
        self.audit_file_path = audit_file_path
        
        # Ensure log directory exists
        import os
        os.makedirs(os.path.dirname(audit_file_path), exist_ok=True)
    
    async def log_kyc_request(
        self, 
        correlation_id: str, 
        citizen_id_masked: str, 
        action: str, 
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log KYC request activity to file"""
        
        audit_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "event_type": "kyc_request",
            "action": action,
            "correlation_id": correlation_id,
            "citizen_id_masked": citizen_id_masked,
            "metadata": metadata or {}
        }
        
        await self._write_audit_log(audit_entry)
    
    async def log_security_event(
        self, 
        event_type: str, 
        details: Dict[str, Any]
    ) -> None:
        """Log security-related events to file"""
        
        security_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "event_type": "security_event",
            "security_event_type": event_type,
            "details": details
        }
        
        await self._write_audit_log(security_entry)
    
    async def _write_audit_log(self, entry: Dict[str, Any]) -> None:
        """Write audit log entry to file"""
        try:
            with open(self.audit_file_path, 'a', encoding='utf-8') as f:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')
        except Exception as e:
            logger.error(f"Failed to write audit log: {str(e)}")


class DatabaseAuditService(AuditService):
    """Audit service implementation using database storage"""
    
    def __init__(self, database_connection):
        self.db = database_connection
    
    async def log_kyc_request(
        self, 
        correlation_id: str, 
        citizen_id_masked: str, 
        action: str, 
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log KYC request activity to database"""
        
        try:
            # In a real implementation, this would insert into audit table
            query = """
            INSERT INTO audit_logs (
                timestamp, event_type, action, correlation_id, 
                citizen_id_masked, metadata
            ) VALUES (?, ?, ?, ?, ?, ?)
            """
            
            await self.db.execute(query, (
                datetime.utcnow(),
                "kyc_request",
                action,
                correlation_id,
                citizen_id_masked,
                json.dumps(metadata or {})
            ))
            
        except Exception as e:
            logger.error(f"Failed to write audit log to database: {str(e)}")
    
    async def log_security_event(
        self, 
        event_type: str, 
        details: Dict[str, Any]
    ) -> None:
        """Log security-related events to database"""
        
        try:
            query = """
            INSERT INTO security_logs (
                timestamp, event_type, details
            ) VALUES (?, ?, ?)
            """
            
            await self.db.execute(query, (
                datetime.utcnow(),
                event_type,
                json.dumps(details)
            ))
            
        except Exception as e:
            logger.error(f"Failed to write security log to database: {str(e)}")
