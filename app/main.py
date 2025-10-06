"""FastAPI application for NID OCR service."""
import time
import logging
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, File, UploadFile, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from app.config import get_settings
from app.models import OCRResponse, ErrorResponse, HealthResponse
from app.ocr_service import ocr_service
from app.prompts import DocumentType
from app.utils import setup_logging, validate_image_file, save_upload_file

settings = get_settings()
setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan events."""
    # Startup
    logger.info("Starting NID OCR API...")
    logger.info(f"Model: {settings.model_path}")
    logger.info(f"Max file size: {settings.max_file_size / 1024 / 1024}MB")
    
    # Ensure upload directory exists
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    
    yield
    
    # Shutdown
    logger.info("Shutting down NID OCR API...")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Production-grade OCR API for Bangladeshi NID cards",
    lifespan=lifespan,
    docs_url=f"{settings.api_prefix}/docs",
    redoc_url=f"{settings.api_prefix}/redoc",
    openapi_url=f"{settings.api_prefix}/openapi.json"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get(
    f"{settings.api_prefix}/health",
    response_model=HealthResponse,
    tags=["Health"]
)
async def health_check():
    """
    Health check endpoint.
    
    Returns service status and model availability.
    """
    return HealthResponse(
        status="healthy" if ocr_service.is_model_loaded else "degraded",
        model_loaded=ocr_service.is_model_loaded,
        version=settings.app_version,
        device=ocr_service.device_info,
        cache_enabled=settings.enable_caching
    )


@app.post(
    f"{settings.api_prefix}/ocr",
    response_model=OCRResponse,
    responses={
        200: {"description": "Successful OCR processing"},
        400: {"model": ErrorResponse, "description": "Invalid request"},
        413: {"model": ErrorResponse, "description": "File too large"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    },
    tags=["OCR"]
)
async def process_nid_ocr(
    file: UploadFile = File(..., description="NID card image (front side)")
):
    """
    Process NID card image and extract information.
    
    **Supported formats**: JPG, JPEG, PNG
    
    **Max file size**: 10MB
    
    **Returns**:
    - Extracted NID information (name, father/mother name, NID number, DOB)
    - Processing time in milliseconds
    - Status code
    
    **Example**:
    ```bash
    curl -X POST "http://localhost:8000/api/v1/ocr" \\
         -H "accept: application/json" \\
         -H "Content-Type: multipart/form-data" \\
         -F "file=@nid_image.jpg"
    ```
    """
    start_time = time.time()
    temp_file_path = None
    
    try:
        # Validate file
        validate_image_file(file, settings.max_file_size, settings.allowed_extensions)
        
        # Save uploaded file temporarily
        temp_file_path = await save_upload_file(file, settings.upload_dir)
        
        # Process OCR for NID
        nid_data, raw_output, processing_time = ocr_service.process_image(
            str(temp_file_path),
            document_type=DocumentType.NID
        )
        
        # Total processing time including file I/O
        total_time = (time.time() - start_time) * 1000
        
        logger.info(f"NID OCR completed in {total_time:.2f}ms for file: {file.filename}")
        
        return OCRResponse(
            success=True,
            data=nid_data,
            processing_time_ms=round(total_time, 2),
            message="NID OCR processing completed successfully",
            document_type="nid",
            raw_output=raw_output if settings.debug else None
        )
        
    except ValueError as e:
        # Validation errors
        processing_time = (time.time() - start_time) * 1000
        logger.warning(f"Validation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": str(e),
                "error_code": "VALIDATION_ERROR",
                "processing_time_ms": round(processing_time, 2)
            }
        )
    
    except RuntimeError as e:
        # OCR processing errors
        processing_time = (time.time() - start_time) * 1000
        logger.error(f"OCR error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error": str(e),
                "error_code": "OCR_ERROR",
                "processing_time_ms": round(processing_time, 2)
            }
        )
    
    except Exception as e:
        # Unexpected errors
        processing_time = (time.time() - start_time) * 1000
        logger.exception(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error": "Internal server error",
                "error_code": "INTERNAL_ERROR",
                "processing_time_ms": round(processing_time, 2)
            }
        )
    
    finally:
        # Clean up temporary file
        if temp_file_path and temp_file_path.exists():
            try:
                temp_file_path.unlink()
            except Exception as e:
                logger.warning(f"Failed to delete temp file: {str(e)}")


@app.post(
    f"{settings.api_prefix}/ocr/driving-license",
    response_model=OCRResponse,
    responses={
        200: {"description": "Successful OCR processing"},
        400: {"model": ErrorResponse, "description": "Invalid request"},
        413: {"model": ErrorResponse, "description": "File too large"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    },
    tags=["OCR"]
)
async def process_driving_license_ocr(
    file: UploadFile = File(..., description="Driving license image")
):
    """
    Process Driving License image and extract information.
    
    **Supported formats**: JPG, JPEG, PNG
    
    **Max file size**: 10MB
    
    **Returns**:
    - Extracted driving license information (name, father/husband, DOB, license number, etc.)
    - Processing time in milliseconds
    - Status code
    
    **Example**:
    ```bash
    curl -X POST "http://localhost:8000/api/v1/ocr/driving-license" \\
         -H "accept: application/json" \\
         -H "Content-Type: multipart/form-data" \\
         -F "file=@driving_license.jpg"
    ```
    """
    start_time = time.time()
    temp_file_path = None
    
    try:
        # Validate file
        validate_image_file(file, settings.max_file_size, settings.allowed_extensions)
        
        # Save uploaded file temporarily
        temp_file_path = await save_upload_file(file, settings.upload_dir)
        
        # Process OCR for Driving License
        license_data, raw_output, processing_time = ocr_service.process_image(
            str(temp_file_path),
            document_type=DocumentType.DRIVING_LICENSE
        )
        
        # Total processing time including file I/O
        total_time = (time.time() - start_time) * 1000
        
        logger.info(f"Driving License OCR completed in {total_time:.2f}ms for file: {file.filename}")
        
        return OCRResponse(
            success=True,
            data=license_data,
            processing_time_ms=round(total_time, 2),
            message="Driving License OCR processing completed successfully",
            document_type="driving_license",
            raw_output=raw_output if settings.debug else None
        )
        
    except ValueError as e:
        # Validation errors
        processing_time = (time.time() - start_time) * 1000
        logger.warning(f"Validation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": str(e),
                "error_code": "VALIDATION_ERROR",
                "processing_time_ms": round(processing_time, 2)
            }
        )
    
    except RuntimeError as e:
        # OCR processing errors
        processing_time = (time.time() - start_time) * 1000
        logger.error(f"OCR error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error": str(e),
                "error_code": "OCR_ERROR",
                "processing_time_ms": round(processing_time, 2)
            }
        )
    
    except Exception as e:
        # Unexpected errors
        processing_time = (time.time() - start_time) * 1000
        logger.exception(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error": "Internal server error",
                "error_code": "INTERNAL_ERROR",
                "processing_time_ms": round(processing_time, 2)
            }
        )
    
    finally:
        # Clean up temporary file
        if temp_file_path and temp_file_path.exists():
            try:
                temp_file_path.unlink()
            except Exception as e:
                logger.warning(f"Failed to delete temp file: {str(e)}")


@app.post(
    f"{settings.api_prefix}/ocr/passport",
    response_model=OCRResponse,
    responses={
        200: {"description": "Successful OCR processing"},
        400: {"model": ErrorResponse, "description": "Invalid request"},
        413: {"model": ErrorResponse, "description": "File too large"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    },
    tags=["OCR"]
)
async def process_passport_ocr(
    file: UploadFile = File(..., description="Passport image")
):
    """
    Process Passport image and extract information.
    
    **Supported formats**: JPG, JPEG, PNG
    
    **Max file size**: 10MB
    
    **Returns**:
    - Extracted passport information (name, passport number, dates, etc.)
    - Processing time in milliseconds
    - Status code
    
    **Example**:
    ```bash
    curl -X POST "http://localhost:8000/api/v1/ocr/passport" \\
         -H "accept: application/json" \\
         -H "Content-Type: multipart/form-data" \\
         -F "file=@passport.jpg"
    ```
    """
    start_time = time.time()
    temp_file_path = None
    
    try:
        # Validate file
        validate_image_file(file, settings.max_file_size, settings.allowed_extensions)
        
        # Save uploaded file temporarily
        temp_file_path = await save_upload_file(file, settings.upload_dir)
        
        # Process OCR for Passport
        passport_data, raw_output, processing_time = ocr_service.process_image(
            str(temp_file_path),
            document_type=DocumentType.PASSPORT
        )
        
        # Total processing time including file I/O
        total_time = (time.time() - start_time) * 1000
        
        logger.info(f"Passport OCR completed in {total_time:.2f}ms for file: {file.filename}")
        
        return OCRResponse(
            success=True,
            data=passport_data,
            processing_time_ms=round(total_time, 2),
            message="Passport OCR processing completed successfully",
            document_type="passport",
            raw_output=raw_output if settings.debug else None
        )
        
    except ValueError as e:
        # Validation errors
        processing_time = (time.time() - start_time) * 1000
        logger.warning(f"Validation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": str(e),
                "error_code": "VALIDATION_ERROR",
                "processing_time_ms": round(processing_time, 2)
            }
        )
    
    except RuntimeError as e:
        # OCR processing errors
        processing_time = (time.time() - start_time) * 1000
        logger.error(f"OCR error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error": str(e),
                "error_code": "OCR_ERROR",
                "processing_time_ms": round(processing_time, 2)
            }
        )
    
    except Exception as e:
        # Unexpected errors
        processing_time = (time.time() - start_time) * 1000
        logger.exception(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error": "Internal server error",
                "error_code": "INTERNAL_ERROR",
                "processing_time_ms": round(processing_time, 2)
            }
        )
    
    finally:
        # Clean up temporary file
        if temp_file_path and temp_file_path.exists():
            try:
                temp_file_path.unlink()
            except Exception as e:
                logger.warning(f"Failed to delete temp file: {str(e)}")


@app.post(
    f"{settings.api_prefix}/cache/clear",
    tags=["Admin"]
)
async def clear_cache():
    """
    Clear the OCR result cache.
    
    This endpoint clears all cached OCR results.
    """
    ocr_service.clear_cache()
    return {"success": True, "message": "Cache cleared successfully"}


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler."""
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.detail
    )


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
