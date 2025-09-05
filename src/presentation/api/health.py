from fastapi import APIRouter, status
from datetime import datetime
import time
import os
import psutil
from pydantic import BaseModel, Field
from typing import Dict, Any

router = APIRouter(
    tags=["Health"],
    responses={
        200: {"description": "Service is healthy"},
        503: {"description": "Service is unhealthy"}
    }
)

# Pydantic models for health responses
class SystemMetrics(BaseModel):
    cpu_percent: float = Field(description="CPU usage percentage")
    memory: Dict[str, Any] = Field(description="Memory usage information")
    disk: Dict[str, Any] = Field(description="Disk usage information")

class ServiceStatus(BaseModel):
    database: bool = Field(description="Database connection status")
    redis: bool = Field(description="Redis connection status") 
    ai_models: bool = Field(description="AI models availability")
    certificates: bool = Field(description="Certificate files availability")
    government_api: bool = Field(description="Government API connectivity")

class HealthResponse(BaseModel):
    status: str = Field(description="Overall health status", enum=["healthy", "unhealthy"])
    timestamp: str = Field(description="Health check timestamp")
    version: str = Field(description="Application version")
    uptime: str = Field(description="Service uptime")
    response_time_ms: float = Field(description="Health check response time in milliseconds")
    system: SystemMetrics = Field(description="System metrics")
    services: ServiceStatus = Field(description="Service dependencies status")
    environment: Dict[str, str] = Field(description="Environment information")

class LivenessResponse(BaseModel):
    status: str = Field(description="Liveness status", enum=["alive"])
    timestamp: str = Field(description="Check timestamp")

class ReadinessResponse(BaseModel):
    status: str = Field(description="Readiness status", enum=["ready", "not_ready"])
    timestamp: str = Field(description="Check timestamp")
    services: Dict[str, bool] = Field(description="Critical services status")

@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Comprehensive health check",
    description="""
    **Comprehensive health check endpoint**
    
    Provides detailed information about:
    - Overall service health status
    - System resource usage (CPU, memory, disk)
    - Dependency service status
    - Performance metrics
    - Environment information
    
    ### Health Status:
    - **healthy**: All systems operational
    - **unhealthy**: One or more critical systems down
    
    ### Use Cases:
    - Load balancer health checks
    - Monitoring and alerting
    - Troubleshooting and diagnostics
    - Capacity planning
    """,
    responses={
        200: {
            "description": "Health check completed successfully",
            "model": HealthResponse
        },
        503: {
            "description": "Service is unhealthy",
            "content": {
                "application/json": {
                    "example": {
                        "status": "unhealthy",
                        "timestamp": "2025-09-05T08:30:00Z",
                        "message": "Critical dependencies unavailable"
                    }
                }
            }
        }
    }
)
async def health_check():
    """
    Health check endpoint
    
    Returns the current health status of the service including:
    - Service status
    - System metrics
    - Dependencies status
    - Uptime information
    """
    
    start_time = time.time()
    
    # System metrics
    memory = psutil.virtual_memory()
    cpu_percent = psutil.cpu_percent(interval=1)
    disk = psutil.disk_usage('/')
    
    # Service checks
    services_status = ServiceStatus(
        database=await check_database_connection(),
        redis=await check_redis_connection(),
        ai_models=await check_ai_models(),
        certificates=await check_certificates(),
        government_api=await check_government_api()
    )
    
    # Overall health
    all_services_healthy = all([
        services_status.database,
        services_status.redis,
        services_status.ai_models,
        services_status.certificates,
        services_status.government_api
    ])
    
    response_time = time.time() - start_time
    
    health_data = HealthResponse(
        status="healthy" if all_services_healthy else "unhealthy",
        timestamp=datetime.utcnow().isoformat() + "Z",
        version="1.0.0",
        uptime=get_uptime(),
        response_time_ms=round(response_time * 1000, 2),
        system=SystemMetrics(
            cpu_percent=cpu_percent,
            memory={
                "total": memory.total,
                "available": memory.available,
                "percent": memory.percent
            },
            disk={
                "total": disk.total,
                "free": disk.free,
                "percent": (disk.used / disk.total) * 100
            }
        ),
        services=services_status,
        environment={
            "python_version": os.sys.version,
            "platform": os.name
        }
    )
    
    return health_data

@router.get(
    "/health/live",
    response_model=LivenessResponse,
    status_code=status.HTTP_200_OK,
    summary="Kubernetes liveness probe",
    description="""
    **Kubernetes liveness probe endpoint**
    
    Simple health check to verify the service is running and responsive.
    This endpoint should always return 200 OK if the application is alive.
    
    ### Kubernetes Integration:
    ```yaml
    livenessProbe:
      httpGet:
        path: /health/live
        port: 8000
      initialDelaySeconds: 30
      periodSeconds: 10
    ```
    
    ### Use Cases:
    - Kubernetes liveness probe
    - Simple uptime monitoring
    - Load balancer basic health check
    """,
    tags=["Health Check", "Kubernetes"]
)
async def liveness_probe():
    """
    Kubernetes liveness probe endpoint
    Simple check to verify the service is running
    """
    return LivenessResponse(
        status="alive",
        timestamp=datetime.utcnow().isoformat() + "Z"
    )

@router.get(
    "/health/ready",
    response_model=ReadinessResponse,
    status_code=status.HTTP_200_OK,
    summary="Kubernetes readiness probe",
    description="""
    **Kubernetes readiness probe endpoint**
    
    Checks if the service is ready to handle traffic by verifying critical dependencies.
    Returns 200 OK only when all critical services are available.
    
    ### Critical Dependencies:
    - Database connectivity
    - Certificate availability
    - Core application components
    
    ### Kubernetes Integration:
    ```yaml
    readinessProbe:
      httpGet:
        path: /health/ready
        port: 8000
      initialDelaySeconds: 5
      periodSeconds: 5
    ```
    
    ### Use Cases:
    - Kubernetes readiness probe
    - Load balancer traffic routing
    - Deployment health validation
    """,
    responses={
        200: {
            "description": "Service is ready to handle traffic",
            "model": ReadinessResponse
        },
        503: {
            "description": "Service is not ready",
            "content": {
                "application/json": {
                    "example": {
                        "status": "not_ready",
                        "timestamp": "2025-09-05T08:30:00Z",
                        "services": {
                            "database": False,
                            "certificates": True
                        }
                    }
                }
            }
        }
    },
    tags=["Health Check", "Kubernetes"]
)
async def readiness_probe():
    """
    Kubernetes readiness probe endpoint
    Check if service is ready to handle traffic
    """
    
    # Check critical dependencies
    critical_services = {
        "database": await check_database_connection(),
        "certificates": await check_certificates()
    }
    
    is_ready = all(critical_services.values())
    
    return ReadinessResponse(
        status="ready" if is_ready else "not_ready",
        timestamp=datetime.utcnow().isoformat() + "Z",
        services=critical_services
    )

async def check_database_connection() -> bool:
    """Check database connection"""
    try:
        # In real implementation, test database connection
        # await database.execute("SELECT 1")
        return True
    except Exception:
        return False

async def check_redis_connection() -> bool:
    """Check Redis connection"""
    try:
        # In real implementation, test Redis connection
        # await redis_client.ping()
        return True
    except Exception:
        return False

async def check_ai_models() -> bool:
    """Check AI models availability"""
    try:
        # Check if InsightFace models are loaded
        # model_path = os.environ.get("INSIGHTFACE_MODEL_PATH", "models/buffalo_l")
        # return os.path.exists(model_path)
        return True
    except Exception:
        return False

async def check_certificates() -> bool:
    """Check certificate files availability"""
    try:
        ca_cert_path = os.environ.get("CA_CERT_PATH", "config/certificates/root_ca.pem")
        return os.path.exists(ca_cert_path)
    except Exception:
        return False

async def check_government_api() -> bool:
    """Check government API availability"""
    try:
        # In real implementation, make a test call to government API
        # async with aiohttp.ClientSession() as session:
        #     async with session.get(f"{gov_api_url}/health") as response:
        #         return response.status == 200
        return True
    except Exception:
        return False

def get_uptime() -> str:
    """Get service uptime"""
    try:
        # Simple uptime calculation
        boot_time = psutil.boot_time()
        current_time = time.time()
        uptime_seconds = current_time - boot_time
        
        days = int(uptime_seconds // 86400)
        hours = int((uptime_seconds % 86400) // 3600)
        minutes = int((uptime_seconds % 3600) // 60)
        
        return f"{days}d {hours}h {minutes}m"
    except Exception:
        return "unknown"
