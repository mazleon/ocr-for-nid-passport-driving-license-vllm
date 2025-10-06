"""OCR service with model management and processing logic."""
import json
import time
import logging
from pathlib import Path
from typing import Optional, Tuple, Dict, Union
from functools import lru_cache
from PIL import Image
from transformers import AutoProcessor, AutoModelForImageTextToText
import torch

from app.config import get_settings
from app.models import NIDData, NIDType, DrivingLicenseData, PassportData
from app.prompts import DocumentType, get_prompt_by_document_type
from app.utils import compute_file_hash

logger = logging.getLogger(__name__)
settings = get_settings()


class OCRService:
    """Singleton OCR service for efficient model management."""
    
    _instance: Optional['OCRService'] = None
    _model = None
    _processor = None
    _model_loaded = False
    _cache: Dict[str, Tuple[Union[NIDData, DrivingLicenseData, PassportData], str, float]] = {}
    _device_info: Optional[str] = None
    
    def __new__(cls):
        """Ensure singleton pattern."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize OCR service."""
        if not self._model_loaded:
            self._load_model()
    
    def _load_model(self):
        """Load the OCR model and processor."""
        try:
            logger.info(f"Loading model: {settings.model_path}")
            start_time = time.time()
            
            self._model = AutoModelForImageTextToText.from_pretrained(
                settings.model_path,
                dtype=settings.dtype,
                device_map=settings.device_map,
                trust_remote_code=True
            )
            self._model.eval()
            
            self._processor = AutoProcessor.from_pretrained(
                settings.model_path,
                trust_remote_code=True,
                use_fast=True
            )
            
            self._model_loaded = True
            load_time = time.time() - start_time
            
            # Log device information
            self._device_info = self._get_device_info()
            logger.info(f"Model loaded successfully in {load_time:.2f}s")
            logger.info(f"Device: {self._device_info}")
            logger.info(f"GPU Acceleration: {'Enabled' if torch.cuda.is_available() else 'Disabled'}")
            if torch.cuda.is_available():
                logger.info(f"GPU: {torch.cuda.get_device_name(0)}")
                logger.info(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")
            
        except Exception as e:
            logger.error(f"Failed to load model: {str(e)}")
            raise RuntimeError(f"Model loading failed: {str(e)}")
    
    def _get_device_info(self) -> str:
        """Get device information for logging."""
        if torch.cuda.is_available():
            return f"CUDA ({torch.cuda.get_device_name(0)})"
        elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
            return "MPS (Apple Silicon)"
        else:
            return "CPU"
    
    @property
    def is_model_loaded(self) -> bool:
        """Check if model is loaded."""
        return self._model_loaded
    
    @property
    def device_info(self) -> Optional[str]:
        """Get device information."""
        return self._device_info
    
    def clear_cache(self):
        """Clear the result cache."""
        self._cache.clear()
        logger.info("Cache cleared")
    
    
    def process_image(
        self, 
        image_path: str, 
        document_type: DocumentType = DocumentType.NID,
        use_cache: bool = True
    ) -> Tuple[Union[NIDData, DrivingLicenseData, PassportData], str, float]:
        """
        Process an image and extract document information.
        
        Args:
            image_path: Path to the image file
            document_type: Type of document to process (NID, Driving License, or Passport)
            use_cache: Whether to use cached results
            
        Returns:
            Tuple of (DocumentData, raw_output, processing_time_ms)
        """
        if not self._model_loaded:
            raise RuntimeError("Model not loaded")
        
        # Check cache if enabled
        cache_key = None
        if use_cache and settings.enable_caching:
            file_hash = compute_file_hash(Path(image_path))
            cache_key = f"{document_type.value}_{file_hash}"
            if cache_key in self._cache:
                logger.info(f"Cache hit for {document_type.value}: {image_path}")
                cached_result = self._cache[cache_key]
                # Return cached result with minimal processing time
                return cached_result[0], cached_result[1], 1.0
        
        start_time = time.time()
        
        try:
            # Load and validate image
            image = Image.open(image_path)
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Prepare messages for the model with appropriate prompt
            prompt = get_prompt_by_document_type(document_type)
            logger.debug(f"Processing {document_type.value} document")
            messages = [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": [
                    {"type": "image", "image": f"file://{image_path}"},
                    {"type": "text", "text": prompt},
                ]},
            ]
            
            # Process with model
            text = self._processor.apply_chat_template(
                messages, 
                tokenize=False, 
                add_generation_prompt=True
            )
            inputs = self._processor(
                text=[text], 
                images=[image], 
                padding=True, 
                return_tensors="pt"
            )
            inputs = inputs.to(self._model.device)
            
            # Generate output
            with torch.no_grad():
                output_ids = self._model.generate(
                    **inputs, 
                    max_new_tokens=settings.max_new_tokens, 
                    do_sample=False
                )
            
            generated_ids = [
                output_ids[len(input_ids):] 
                for input_ids, output_ids in zip(inputs.input_ids, output_ids)
            ]
            
            output_text = self._processor.batch_decode(
                generated_ids, 
                skip_special_tokens=True, 
                clean_up_tokenization_spaces=True
            )[0]
            
            # Parse JSON output based on document type
            document_data = self._parse_ocr_output(output_text, document_type)
            
            processing_time = (time.time() - start_time) * 1000
            
            # Cache result if enabled
            if use_cache and settings.enable_caching and cache_key:
                self._cache[cache_key] = (document_data, output_text, processing_time)
                logger.debug(f"Cached result for {document_type.value}: {image_path}")
            
            return document_data, output_text, processing_time
            
        except Exception as e:
            processing_time = (time.time() - start_time) * 1000
            logger.error(f"OCR processing failed: {str(e)}")
            raise RuntimeError(f"OCR processing failed: {str(e)}")
    
    def _parse_ocr_output(
        self, 
        output_text: str, 
        document_type: DocumentType
    ) -> Union[NIDData, DrivingLicenseData, PassportData]:
        """
        Parse OCR output text to appropriate data model.
        
        Args:
            output_text: Raw OCR output
            document_type: Type of document being processed
            
        Returns:
            NIDData, DrivingLicenseData, or PassportData object
        """
        try:
            # Try to extract JSON from the output
            output_text = output_text.strip()
            
            # Find JSON block if wrapped in markdown or other text
            if "```json" in output_text:
                start = output_text.find("```json") + 7
                end = output_text.find("```", start)
                output_text = output_text[start:end].strip()
            elif "```" in output_text:
                start = output_text.find("```") + 3
                end = output_text.find("```", start)
                output_text = output_text[start:end].strip()
            
            # Find JSON object
            if "{" in output_text and "}" in output_text:
                start = output_text.find("{")
                end = output_text.rfind("}") + 1
                output_text = output_text[start:end]
            
            # Parse JSON
            data = json.loads(output_text)
            
            # Return appropriate model based on document type
            if document_type == DocumentType.NID:
                # Map card_type string to enum
                card_type_str = data.get("card_type", "unknown").lower()
                if card_type_str == "smart":
                    card_type = NIDType.SMART
                elif card_type_str == "old":
                    card_type = NIDType.OLD
                else:
                    card_type = NIDType.UNKNOWN
                
                return NIDData(
                    name_en=data.get("name_en", ""),
                    name_bn=data.get("name_bn", ""),
                    father_name_bn=data.get("father_name_bn", ""),
                    mother_name_bn=data.get("mother_name_bn", ""),
                    nid_number=data.get("nid_number", ""),
                    date_of_birth=data.get("date_of_birth", ""),
                    card_type=card_type
                )
            
            elif document_type == DocumentType.DRIVING_LICENSE:
                return DrivingLicenseData(
                    name_en=data.get("name_en", ""),
                    father_or_husband_name_en=data.get("father_or_husband_name_en", ""),
                    date_of_birth=data.get("date_of_birth", ""),
                    blood_group=data.get("blood_group", ""),
                    license_number=data.get("license_number", ""),
                    issue_date=data.get("issue_date", ""),
                    validity_date=data.get("validity_date", ""),
                    issuing_authority=data.get("issuing_authority", "")
                )
            
            elif document_type == DocumentType.PASSPORT:
                return PassportData(
                    passport_type=data.get("passport_type", ""),
                    country_code=data.get("country_code", ""),
                    passport_number=data.get("passport_number", ""),
                    surname=data.get("surname", ""),
                    given_name=data.get("given_name", ""),
                    nationality=data.get("nationality", ""),
                    date_of_birth=data.get("date_of_birth", ""),
                    sex=data.get("sex", ""),
                    place_of_birth=data.get("place_of_birth", ""),
                    date_of_issue=data.get("date_of_issue", ""),
                    date_of_expiry=data.get("date_of_expiry", ""),
                    issuing_authority=data.get("issuing_authority", ""),
                    personal_number=data.get("personal_number", ""),
                    previous_passport_number=data.get("previous_passport_number", "")
                )
            
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse JSON output: {str(e)}")
            # Return empty data model if parsing fails
            if document_type == DocumentType.NID:
                return NIDData()
            elif document_type == DocumentType.DRIVING_LICENSE:
                return DrivingLicenseData()
            else:
                return PassportData()
        except Exception as e:
            logger.error(f"Error parsing OCR output: {str(e)}")
            if document_type == DocumentType.NID:
                return NIDData()
            elif document_type == DocumentType.DRIVING_LICENSE:
                return DrivingLicenseData()
            else:
                return PassportData()


# Global service instance
ocr_service = OCRService()
