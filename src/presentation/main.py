from fastapi import FastAPI, HTTPException, Depends, Request, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
import time
import uuid
from datetime import datetime
import logging
import structlog

from src.presentation.api.kyc_simple import router as kyc_router
from src.presentation.api.health import router as health_router
from src.presentation.api.demo import router as demo_router
from src.presentation.api.face_demo import router as face_router
from src.presentation.middleware.rate_limiting import RateLimitMiddleware
from src.presentation.middleware.correlation_id import CorrelationIdMiddleware
from src.presentation.middleware.logging import LoggingMiddleware
from src.presentation.middleware.security import SecurityMiddleware
from src.application.dto import ErrorResponse

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger(__name__)

# Create FastAPI app with enhanced Swagger configuration
app = FastAPI(
    title="🛡️ Gaea eKYC System",
    description="""
## Electronic Know Your Customer Verification System

Hệ thống xác thực danh tính điện tử (eKYC) cho Căn cước công dân Việt Nam sử dụng công nghệ NFC và AI.

### Tính năng chính:
- 🔒 **Xác thực chữ ký số**: Kiểm tra tính toàn vẹn dữ liệu chip CCCD
- 🎯 **Trích xuất thông tin**: Giải mã dữ liệu theo chuẩn ICAO LDS/ASN.1
- 🤖 **AI Biometric**: So khớp khuôn mặt với công nghệ InsightFace
- 🏛️ **Tích hợp chính phủ**: Xác thực với cơ sở dữ liệu nhà nước
- 📊 **Audit & Monitoring**: Logging, metrics và compliance

### Face Matching Workflow:
1. **Selfie Upload**: Client gửi ảnh selfie cùng với dữ liệu chip
2. **Feature Extraction**: Trích xuất đặc trưng khuôn mặt từ ảnh chip và selfie
3. **Similarity Calculation**: Tính toán độ tương đồng sử dụng cosine similarity
4. **Threshold Verification**: So sánh với ngưỡng (mặc định 85%)
5. **Result**: Trả về 403 Forbidden nếu < threshold, success nếu khớp

### Bảo mật:
- JWT Bearer Authentication
- Rate Limiting (60 requests/minute)
- CORS Protection
- Security Headers
- Audit Logging
    """,
    version="1.0.0",
    contact={
        "name": "Gaea eKYC Support",
        "email": "support@gaea-ekyc.com",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
    docs_url="/docs",  # Enable default Swagger UI
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Security scheme
security = HTTPBearer()

# Add middleware (simplified)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(kyc_router, prefix="/api/v1")
app.include_router(health_router)
app.include_router(demo_router, prefix="/api/v1")
app.include_router(face_router, prefix="/api/v1")

# Global exception handler
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    correlation_id = getattr(request.state, 'correlation_id', str(uuid.uuid4()))
    
    error_response = ErrorResponse(
        error=exc.__class__.__name__,
        message=exc.detail,
        correlation_id=correlation_id,
        timestamp=datetime.utcnow().isoformat() + "Z"
    )
    
    logger.error(
        "HTTP exception occurred",
        status_code=exc.status_code,
        detail=exc.detail,
        correlation_id=correlation_id,
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.__dict__
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    correlation_id = getattr(request.state, 'correlation_id', str(uuid.uuid4()))
    
    error_response = ErrorResponse(
        error="InternalServerError",
        message="An internal server error occurred",
        correlation_id=correlation_id,
        timestamp=datetime.utcnow().isoformat() + "Z"
    )
    
    logger.error(
        "Unhandled exception occurred",
        exception=str(exc),
        exception_type=exc.__class__.__name__,
        correlation_id=correlation_id,
        path=request.url.path,
        exc_info=True
    )
    
    return JSONResponse(
        status_code=500,
        content=error_response.__dict__
    )

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    logger.info("Starting Gaea eKYC System...")
    
    # Initialize biometric service
    try:
        from src.infrastructure.ai.insightface_service import create_biometric_service
        biometric_service = create_biometric_service()
        app.state.biometric_service = biometric_service
        logger.info("Biometric service initialized successfully")
    except Exception as e:
        logger.warning(f"Failed to initialize biometric service: {e}")
        app.state.biometric_service = None
    
    # Initialize other services, databases, etc.
    # await initialize_database()
    # await load_certificates()
    
    logger.info("Gaea eKYC System started successfully")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown"""
    logger.info("Shutting down Gaea eKYC System...")
    
    # Cleanup resources
    # await cleanup_database_connections()
    # await cleanup_ai_models()
    
    logger.info("Gaea eKYC System shut down successfully")

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "service": "Gaea eKYC System",
        "version": "1.0.0",
        "status": "running",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "docs_url": "/docs",
        "redoc_url": "/redoc",
        "openapi_url": "/openapi.json"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
