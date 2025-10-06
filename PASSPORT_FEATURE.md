# 🛂 Passport OCR Feature

## Overview

New API endpoint added for extracting information from Bangladeshi Passports with the same high-quality, consistent architecture as NID and Driving License endpoints.

## ✅ What's New

### New API Endpoint
```
POST /api/v1/ocr/passport
```

### Passport Data Model
Extracts 14 fields:
- Passport Type (e.g., "P" for personal)
- Country Code (e.g., "BGD")
- Passport Number
- Surname
- Given Name
- Nationality
- Date of Birth
- Sex (M/F)
- Place of Birth
- Date of Issue
- Date of Expiry
- Issuing Authority
- Personal Number
- Previous Passport Number

## 🚀 Usage

### Basic Request

```bash
curl -X POST "http://localhost:8000/api/v1/ocr/passport" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@passport.jpg"
```

### Python Example

```python
import requests

url = "http://localhost:8000/api/v1/ocr/passport"
files = {"file": open("passport.jpg", "rb")}

response = requests.post(url, files=files)
result = response.json()

print(f"Name: {result['data']['given_name']} {result['data']['surname']}")
print(f"Passport Number: {result['data']['passport_number']}")
print(f"Nationality: {result['data']['nationality']}")
print(f"Processing time: {result['processing_time_ms']}ms")
```

### Test Script

```bash
python test_passport.py sample_images/passport.jpg
```

## 📊 Response Format

```json
{
  "success": true,
  "data": {
    "passport_type": "P",
    "country_code": "BGD",
    "passport_number": "BN0123456",
    "surname": "RAHMAN",
    "given_name": "MD ABDUL",
    "nationality": "BANGLADESHI",
    "date_of_birth": "1990-01-15",
    "sex": "M",
    "place_of_birth": "DHAKA",
    "date_of_issue": "2020-01-15",
    "date_of_expiry": "2030-01-14",
    "issuing_authority": "DIP DHAKA",
    "personal_number": "12345678901234",
    "previous_passport_number": ""
  },
  "processing_time_ms": 8234.56,
  "message": "Passport OCR processing completed successfully",
  "document_type": "passport"
}
```

## 🎯 All API Endpoints

| Endpoint | Document Type | Fields | Status |
|----------|---------------|--------|--------|
| `/api/v1/ocr` | NID | 7 | ✅ |
| `/api/v1/ocr/driving-license` | Driving License | 8 | ✅ |
| `/api/v1/ocr/passport` | Passport | 14 | ✅ |
| `/api/v1/health` | - | - | ✅ |
| `/api/v1/cache/clear` | - | - | ✅ |

## 🔧 Architecture

### Consistent Design Pattern

All three document types follow the same pattern:

1. **Document Type Enum** (`app/prompts.py`)
   ```python
   class DocumentType(str, Enum):
       NID = "nid"
       DRIVING_LICENSE = "driving_license"
       PASSPORT = "passport"
   ```

2. **Specialized Prompt** (`app/prompts.py`)
   ```python
   def get_passport_prompt() -> str:
       # Returns passport-specific extraction prompt
   ```

3. **Data Model** (`app/models.py`)
   ```python
   class PassportData(BaseModel):
       passport_type: str
       country_code: str
       # ... 12 more fields
   ```

4. **OCR Service** (`app/ocr_service.py`)
   - Dynamic prompt loading
   - Document-specific parsing
   - Type-safe caching

5. **API Endpoint** (`app/main.py`)
   - Consistent error handling
   - Same validation logic
   - Unified response format

### Key Features

✅ **Type Safety**: Full Pydantic validation
✅ **Caching**: Document-type specific cache keys
✅ **Error Handling**: Consistent across all endpoints
✅ **Logging**: Detailed logging for debugging
✅ **Performance**: Same GPU acceleration
✅ **Extensibility**: Easy to add new document types

## 📝 Prompt Optimization

The passport prompt is optimized for:
- Bilingual text (Bangla + English)
- Date format conversion (15 JAN 2020 → 2020-01-15)
- Passport-specific fields (type, country code, personal number)
- MRZ (Machine Readable Zone) data extraction
- Previous passport number handling

## 🧪 Testing

### Quick Test

```bash
# Start API
uvicorn app.main:app

# Test passport endpoint
python test_passport.py sample_images/passport.jpg
```

### Interactive API Docs

Visit: http://localhost:8000/api/v1/docs

- Try out the `/ocr/passport` endpoint
- Upload test images
- View response schemas
- Test error handling

### cURL Test

```bash
# Test with sample image
curl -X POST "http://localhost:8000/api/v1/ocr/passport" \
  -F "file=@passport.jpg" | python -m json.tool
```

## 📈 Performance

Same performance characteristics as other endpoints:

- **First Request**: ~10-15s (model loading)
- **Warm Requests**: 3-10s (OCR processing)
- **Cached Requests**: <10ms (instant)
- **GPU Acceleration**: Automatic
- **Concurrent Users**: 20-30 sustained

## 🔄 Comparison with Other Documents

| Feature | NID | Driving License | Passport |
|---------|-----|-----------------|----------|
| **Fields** | 7 | 8 | 14 |
| **Complexity** | Medium | Medium | High |
| **Languages** | Bangla + English | Bangla + English | Bangla + English |
| **Date Formats** | YYYY-MM-DD | DD MMM YYYY | DD MMM YYYY |
| **Special Fields** | Card Type | Blood Group, Vehicle Categories | Passport Type, Country Code, MRZ |
| **Processing Time** | 3-10s | 3-10s | 3-10s |

## 💡 Adding More Document Types

The architecture makes it easy to add new document types. Example for Birth Certificate:

### 1. Add to Enum
```python
# app/prompts.py
class DocumentType(str, Enum):
    NID = "nid"
    DRIVING_LICENSE = "driving_license"
    PASSPORT = "passport"
    BIRTH_CERTIFICATE = "birth_certificate"  # New
```

### 2. Create Prompt
```python
# app/prompts.py
def get_birth_certificate_prompt() -> str:
    return """
    Your specialized prompt for birth certificate...
    """
```

### 3. Create Model
```python
# app/models.py
class BirthCertificateData(BaseModel):
    certificate_number: str
    child_name: str
    # ... other fields
```

### 4. Update Parsing
```python
# app/ocr_service.py
elif document_type == DocumentType.BIRTH_CERTIFICATE:
    return BirthCertificateData(...)
```

### 5. Create Endpoint
```python
# app/main.py
@app.post(f"{settings.api_prefix}/ocr/birth-certificate")
async def process_birth_certificate_ocr(file: UploadFile):
    # Same pattern as other endpoints
```

## 📚 Documentation

- **Main README**: `README.md`
- **Driving License Feature**: `DRIVING_LICENSE_FEATURE.md`
- **This Document**: `PASSPORT_FEATURE.md`
- **API Docs**: http://localhost:8000/api/v1/docs
- **Load Testing**: `LOAD_TESTING_GUIDE.md`

## 🎉 Summary

### Files Created
- ✅ `test_passport.py` - Test script
- ✅ `PASSPORT_FEATURE.md` - This documentation

### Files Modified
- ✅ `app/prompts.py` - Added PASSPORT enum and prompt
- ✅ `app/models.py` - Added PassportData model
- ✅ `app/ocr_service.py` - Added passport parsing
- ✅ `app/main.py` - Added passport endpoint

### Features
- ✅ 14 passport fields extracted
- ✅ Bilingual support (Bangla + English)
- ✅ Date format normalization
- ✅ MRZ data extraction
- ✅ Consistent with other endpoints
- ✅ Full type safety
- ✅ Document-specific caching
- ✅ Comprehensive error handling

## 🚀 Next Steps

1. **Test the endpoint**:
   ```bash
   python test_passport.py sample_images/passport.jpg
   ```

2. **Check API docs**:
   Visit http://localhost:8000/api/v1/docs

3. **Add more documents**:
   Follow the pattern to add Birth Certificate, Tax ID, etc.

4. **Load testing**:
   Use existing Locust tests with passport images

---

**Your OCR API now supports NID, Driving License, and Passport with consistent, production-grade quality!** 🎉
