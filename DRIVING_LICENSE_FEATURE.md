# 🚗 Driving License OCR Feature

## Overview

New API endpoint added for extracting information from Bangladeshi Driving Licenses with dynamic prompt handling.

## ✅ What's New

### 1. **New API Endpoint**
```
POST /api/v1/ocr/driving-license
```

### 2. **Dynamic Prompt System**
- Document-type specific prompts
- Centralized prompt management in `app/prompts.py`
- Easy to extend for new document types

### 3. **Driving License Data Model**
Extracts the following fields:
- Name (English & Bangla)
- Father/Husband Name (English & Bangla)
- Date of Birth
- Blood Group
- License Number
- Issue Date
- Validity Date
- Issuing Authority
- Vehicle Categories (array)

## 📁 Files Created/Modified

### New Files
- `app/prompts.py` - Document-specific prompts and DocumentType enum

### Modified Files
- `app/models.py` - Added `DrivingLicenseData` model
- `app/ocr_service.py` - Updated to support dynamic prompts
- `app/main.py` - Added new endpoint

## 🚀 Usage

### Basic Request

```bash
curl -X POST "http://localhost:8000/api/v1/ocr/driving-license" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@driving_license.jpg"
```

### Python Example

```python
import requests

url = "http://localhost:8000/api/v1/ocr/driving-license"
files = {"file": open("driving_license.jpg", "rb")}

response = requests.post(url, files=files)
result = response.json()

print(f"Name: {result['data']['name_en']}")
print(f"License Number: {result['data']['license_number']}")
print(f"Blood Group: {result['data']['blood_group']}")
print(f"Processing time: {result['processing_time_ms']}ms")
```

### JavaScript Example

```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

const response = await fetch('http://localhost:8000/api/v1/ocr/driving-license', {
  method: 'POST',
  body: formData
});

const result = await response.json();
console.log(result.data);
```

## 📊 Response Format

```json
{
  "success": true,
  "data": {
    "name_en": "MD *** ISLAM CHOWDHURY",
    "name_bn": "",
    "father_or_husband_name_en": "MD *** ISLAM CHOWDHURY",
    "father_or_husband_name_bn": "",
    "date_of_birth": "1992-**-**",
    "blood_group": "O+",
    "license_number": "******",
    "issue_date": "** ** **",
    "validity_date": "** ** **",
    "issuing_authority": "DHAKA, BRTA",
    "vehicle_categories": ["Motorcycle", "Car"]
  },
  "processing_time_ms": 8523.45,
  "message": "Driving License OCR processing completed successfully",
  "document_type": "driving_license"
}
```

## 🔧 Architecture

### Dynamic Prompt System

```python
# app/prompts.py
class DocumentType(str, Enum):
    NID = "nid"
    DRIVING_LICENSE = "driving_license"

def get_prompt_by_document_type(document_type: DocumentType) -> str:
    # Returns appropriate prompt based on document type
```

### OCR Service

```python
# app/ocr_service.py
def process_image(
    image_path: str,
    document_type: DocumentType = DocumentType.NID,
    use_cache: bool = True
) -> Tuple[Union[NIDData, DrivingLicenseData], str, float]:
    # Processes image with document-specific prompt
```

### Caching

Cache keys include document type to prevent conflicts:
```python
cache_key = f"{document_type.value}_{file_hash}"
```

## 📝 Prompt Details

The driving license prompt is optimized for:
- Bilingual text (Bangla + English)
- Date format conversion (31 DEC 1992 → 1992-12-31)
- Blood group extraction
- Vehicle category array parsing
- Authority information extraction

## 🎯 API Endpoints Summary

| Endpoint | Document Type | Description |
|----------|---------------|-------------|
| `/api/v1/ocr` | NID | National ID card OCR |
| `/api/v1/ocr/driving-license` | Driving License | Driving license OCR |
| `/api/v1/health` | - | Health check |
| `/api/v1/cache/clear` | - | Clear cache |

## 🔍 Testing

### Test with Sample Image

```bash
# Start API
uvicorn app.main:app

# Test driving license endpoint
curl -X POST "http://localhost:8000/api/v1/ocr/driving-license" \
  -F "file=@sample_images/driving_license.jpg"
```

### Interactive API Docs

Visit: http://localhost:8000/api/v1/docs

- Try out the new `/ocr/driving-license` endpoint
- Upload test images
- View response schemas

## 🚀 Adding New Document Types

To add support for new document types:

### 1. Add Document Type

```python
# app/prompts.py
class DocumentType(str, Enum):
    NID = "nid"
    DRIVING_LICENSE = "driving_license"
    PASSPORT = "passport"  # New type
```

### 2. Create Prompt Function

```python
# app/prompts.py
def get_passport_prompt() -> str:
    return """
    Your specialized prompt for passport extraction...
    """

# Update get_prompt_by_document_type()
prompts = {
    DocumentType.NID: get_nid_prompt,
    DocumentType.DRIVING_LICENSE: get_driving_license_prompt,
    DocumentType.PASSPORT: get_passport_prompt,  # Add new
}
```

### 3. Create Data Model

```python
# app/models.py
class PassportData(BaseModel):
    passport_number: str = Field(default="", description="Passport number")
    # ... other fields
```

### 4. Update OCR Service

```python
# app/ocr_service.py
# Add parsing logic in _parse_ocr_output()
elif document_type == DocumentType.PASSPORT:
    return PassportData(...)
```

### 5. Create API Endpoint

```python
# app/main.py
@app.post(f"{settings.api_prefix}/ocr/passport")
async def process_passport_ocr(file: UploadFile):
    # Similar to driving license endpoint
```

## 💡 Key Features

### ✅ Consistency
- Same error handling for all document types
- Unified response format
- Consistent caching strategy

### ✅ Maintainability
- Centralized prompt management
- Clear separation of concerns
- Easy to extend

### ✅ Performance
- Document-type specific caching
- Same GPU acceleration
- Efficient prompt switching

### ✅ Flexibility
- Easy to add new document types
- Customizable prompts per document
- Reusable OCR service

## 📚 Related Documentation

- Main README: `README.md`
- API Documentation: http://localhost:8000/api/v1/docs
- Load Testing: `LOAD_TESTING_GUIDE.md`
- Testing Summary: `TESTING_SUMMARY.md`

## 🎉 Summary

You now have:
- ✅ Driving license OCR endpoint
- ✅ Dynamic prompt system
- ✅ Extensible architecture
- ✅ Consistent API design
- ✅ Document-specific caching
- ✅ Full type safety with Pydantic

The system is ready to process both NID cards and driving licenses with the same high-quality OCR engine!
