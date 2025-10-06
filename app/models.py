"""Pydantic models for request/response validation."""
from pydantic import BaseModel, Field
from typing import Optional, List, Union
from enum import Enum


class NIDType(str, Enum):
    """NID card type enumeration."""
    SMART = "smart"
    OLD = "old"
    UNKNOWN = "unknown"


class NIDData(BaseModel):
    """Extracted NID information."""
    name_en: str = Field(default="", description="Name in English")
    name_bn: str = Field(default="", description="Name in Bangla")
    father_name_bn: str = Field(default="", description="Father's name in Bangla")
    mother_name_bn: str = Field(default="", description="Mother's name in Bangla")
    nid_number: str = Field(default="", description="NID number")
    date_of_birth: str = Field(default="", description="Date of birth (YYYY-MM-DD)")
    card_type: Optional[NIDType] = Field(default=NIDType.UNKNOWN, description="Type of NID card")


class DrivingLicenseData(BaseModel):
    """Extracted Driving License information."""
    name_en: str = Field(default="", description="Name in English")
    father_or_husband_name_en: str = Field(default="", description="Father/Husband name in English")
    date_of_birth: str = Field(default="", description="Date of birth (YYYY-MM-DD)")
    blood_group: str = Field(default="", description="Blood group")
    license_number: str = Field(default="", description="Driving license number")
    issue_date: str = Field(default="", description="License issue date")
    validity_date: str = Field(default="", description="License validity date")
    issuing_authority: str = Field(default="", description="Issuing authority")


class PassportData(BaseModel):
    """Extracted Passport information."""
    passport_type: str = Field(default="", description="Passport type (e.g., P for personal)")
    country_code: str = Field(default="", description="Country code (e.g., BGD)")
    passport_number: str = Field(default="", description="Passport number")
    surname: str = Field(default="", description="Surname/Family name")
    given_name: str = Field(default="", description="Given name/First name")
    nationality: str = Field(default="", description="Nationality")
    date_of_birth: str = Field(default="", description="Date of birth (YYYY-MM-DD)")
    sex: str = Field(default="", description="Sex (M/F)")
    place_of_birth: str = Field(default="", description="Place of birth")
    date_of_issue: str = Field(default="", description="Date of issue")
    date_of_expiry: str = Field(default="", description="Date of expiry")
    issuing_authority: str = Field(default="", description="Issuing authority")
    previous_passport_number: str = Field(default="", description="Previous passport number")

class OCRResponse(BaseModel):
    """OCR API response model."""
    success: bool = Field(description="Whether the operation was successful")
    data: Optional[Union[NIDData, DrivingLicenseData, PassportData]] = Field(default=None, description="Extracted document data")
    processing_time_ms: float = Field(description="Processing time in milliseconds")
    message: str = Field(default="", description="Additional information or error message")
    document_type: Optional[str] = Field(default=None, description="Type of document processed")


class ErrorResponse(BaseModel):
    """Error response model."""
    success: bool = False
    error: str = Field(description="Error message")
    error_code: str = Field(description="Error code for client handling")
    processing_time_ms: float = Field(default=0.0)


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(description="Service status")
    model_loaded: bool = Field(description="Whether the model is loaded")
    version: str = Field(description="API version")
    device: Optional[str] = Field(default=None, description="Device being used (GPU/CPU)")
    cache_enabled: bool = Field(default=False, description="Whether caching is enabled")
