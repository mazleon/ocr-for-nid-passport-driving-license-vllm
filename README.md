# NID OCR API

Production-grade OCR API for Bangladeshi National ID (NID) cards, Driving Licenses, and Passports using the Nanonets OCR model.

## Features

- ✅ **Fast & Accurate**: Powered by Nanonets-OCR-s transformer model
- ✅ **Production Ready**: FastAPI with async support, error handling, and logging
- ✅ **Bilingual Support**: Extracts both Bangla and English text
- ✅ **Multi-document Support**: Dynamic prompts for NID, Driving License, and Passport extraction
- ✅ **Smart Validation**: File type, size, and format validation
- ✅ **Performance Metrics**: Returns processing time for each request
- ✅ **Auto Documentation**: Interactive API docs with Swagger UI
- ✅ **Type Safe**: Full Pydantic validation for requests/responses

## Document Support Overview

| Document | Endpoint | Key Fields |
|----------|----------|------------|
| National ID (NID) | `/api/v1/ocr` | Name, Parents, NID, DOB, Card Type |
| Driving License | `/api/v1/ocr/driving-license` | Name, Guardian, DOB, Blood Group, License No., Validity |
| Passport | `/api/v1/ocr/passport` | Passport No., Name, Nationality, DOB, Issue/Expiry |

## Quick Start

### 1. Install Dependencies

```bash
# Using uv (recommended)
uv sync

# Or using pip
pip install -e .
```

### 2. Run the API Server

```bash
# Using uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or using Python
python -m app.main
```

### 3. Access API Documentation

Open your browser and navigate to:
- **Swagger UI**: http://localhost:8000/api/v1/docs
- **ReDoc**: http://localhost:8000/api/v1/redoc

## API Endpoints

### Health Check

```bash
GET /api/v1/health
```

**Response:**

```json
{
  "status": "healthy",
  "model_loaded": true,
  "version": "1.0.0"
}
```

### Driving License OCR Processing

```bash
POST /api/v1/ocr/driving-license
```

**Response:**

```json
{
  "success": true,
  "data": {
    "name_en": "ALEX RAHMAN",
    "father_or_husband_name_en": "MUSA RAHMAN",
    "date_of_birth": "1990-05-15",
    "blood_group": "O+",
    "license_number": "DL-00000001",
    "issue_date": "2023-02-01",
    "validity_date": "2028-02-01",
    "issuing_authority": "DHAKA, BRTA"
  },
  "processing_time_ms": 5123.11,
  "message": "Driving License OCR processing completed successfully",
  "document_type": "driving_license"
}
```

### Passport OCR Processing

```bash
POST /api/v1/ocr/passport
```

**Response:**

```json
{
  "success": true,
  "data": {
    "passport_type": "P",
    "country_code": "BGD",
    "passport_number": "P0000001",
    "surname": "HASAN",
    "given_name": "NILOY",
    "nationality": "BANGLADESHI",
    "date_of_birth": "1988-07-20",
    "sex": "M",
    "place_of_birth": "DHAKA",
    "date_of_issue": "2023-03-15",
    "date_of_expiry": "2033-03-14",
    "issuing_authority": "DIP, DHAKA",
    "previous_passport_number": ""
  },
  "processing_time_ms": 6234.45,
  "message": "Passport OCR processing completed successfully",
  "document_type": "passport"
}
```

### NID OCR Processing

```bash
POST /api/v1/ocr
```

**Request:**

- Method: `POST`
- Content-Type: `multipart/form-data`
- Body: `file` (image file - JPG, JPEG, PNG)
- Max file size: 10MB

**Response:**

```json
{
  "success": true,
  "data": {
    "name_en": "ALEX RAHMAN",
    "name_bn": "আলেক্স রহমান",
    "father_name_bn": "মোহাম্মদ রাকিব",
    "mother_name_bn": "নাজমা আক্তার",
    "nid_number": "0000000000000",
    "date_of_birth": "1990-01-15",
    "card_type": "smart"
  },
  "processing_time_ms": 2450.67,
  "message": "OCR processing completed successfully"
}
```

## Usage Examples

### cURL

```bash
# NID
curl -X POST "http://localhost:8000/api/v1/ocr" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@path/to/nid_image.jpg"

# Driving License
curl -X POST "http://localhost:8000/api/v1/ocr/driving-license" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@path/to/driving_license.jpg"

# Passport
curl -X POST "http://localhost:8000/api/v1/ocr/passport" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@path/to/passport.jpg"
```

### Python

```python
import requests

def run_ocr(endpoint: str, image_path: str):
    files = {"file": open(image_path, "rb")}
    response = requests.post(endpoint, files=files, timeout=60)
    response.raise_for_status()
    result = response.json()
    print(f"Endpoint: {endpoint}")
    print(f"Processing time: {result['processing_time_ms']}ms")
    print(f"Data: {result['data']}")

base_url = "http://localhost:8000/api/v1"

run_ocr(f"{base_url}/ocr", "nid_image.jpg")
run_ocr(f"{base_url}/ocr/driving-license", "driving_license.jpg")
run_ocr(f"{base_url}/ocr/passport", "passport.jpg")
```

### JavaScript/TypeScript

```javascript
async function uploadDocument(endpoint, file) {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(endpoint, {
    method: 'POST',
    body: formData
  });

  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }

  const result = await response.json();
  console.log(endpoint, result.data);
}

const baseUrl = 'http://localhost:8000/api/v1';
await uploadDocument(`${baseUrl}/ocr`, nidFile);
await uploadDocument(`${baseUrl}/ocr/driving-license`, drivingLicenseFile);
await uploadDocument(`${baseUrl}/ocr/passport`, passportFile);
```

## Configuration

Create a `.env` file in the project root (see `.env.example`):

```env
# API Configuration
APP_NAME="NID OCR API"
DEBUG=false

# Model Configuration
MODEL_PATH="nanonets/Nanonets-OCR-s"
MAX_NEW_TOKENS=15000

# File Upload
MAX_FILE_SIZE=10485760  # 10MB

# Logging
LOG_LEVEL="INFO"
```

## Project Structure

```
nanonets-ocr/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI application
│   ├── config.py         # Configuration management
│   ├── models.py         # Pydantic models
│   ├── ocr_service.py    # OCR processing logic
│   ├── prompts.py        # Document-specific prompt templates
│   └── utils.py          # Utility functions
├── tests/                # Load testing and result analysis suite
├── sample_images/        # Test images
├── test_driving_license.py
├── test_passport.py
├── main.py              # Legacy script
├── pyproject.toml       # Dependencies
├── .env.example         # Environment variables template
└── README.md
```

## Performance Optimization

### GPU Acceleration

The API automatically uses GPU if available. Ensure you have:
- CUDA-compatible GPU
- CUDA toolkit installed
- PyTorch with CUDA support

### Model Loading

The model is loaded once at startup using a singleton pattern, ensuring:
- Fast response times (no model reload per request)
- Efficient memory usage
- Thread-safe operations

### Async Processing

All file I/O operations are asynchronous, allowing:
- Non-blocking request handling
- Better concurrency
- Improved throughput

## Error Handling

The API returns structured error responses:

```json
{
  "success": false,
  "error": "Invalid file type. Allowed types: .jpg, .jpeg, .png",
  "error_code": "VALIDATION_ERROR",
  "processing_time_ms": 5.23
}
```

**Error Codes:**
- `VALIDATION_ERROR`: Invalid file format, size, or type
- `OCR_ERROR`: OCR processing failed
- `INTERNAL_ERROR`: Unexpected server error

## Development

### Install Dev Dependencies

```bash
uv sync --all-extras
```

### Run Tests

```bash
pytest
```

### Code Formatting

```bash
black app/
ruff check app/
```

## Deployment

### Docker (Recommended)

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY . .

RUN pip install uv && uv sync

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Production Server

```bash
# Using Gunicorn with Uvicorn workers
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120
```

## System Requirements

- **Python**: 3.12+
- **RAM**: 8GB minimum (16GB recommended)
- **GPU**: NVIDIA GPU with 8GB+ VRAM (optional but recommended)
- **Storage**: 10GB for model weights

## Troubleshooting

### Model Loading Error

If you see `accelerate` import error:
```bash
uv sync  # Reinstall dependencies
```

### Out of Memory

Reduce `MAX_NEW_TOKENS` in `.env`:
```env
MAX_NEW_TOKENS=8000
```

### Slow Processing

- Enable GPU acceleration
- Reduce image resolution before upload
- Use batch processing for multiple images

## Load Testing

Comprehensive load testing suite included for performance benchmarking.

### Quick Test

```bash
# Install test dependencies
uv sync --extra test

# Run quick test (3 minutes, 20 users)
tests\quick_test.bat  # Windows
./tests/quick_test.sh  # Linux/Mac
```

### Full Test Suite

```bash
# Load test (10 min, 50 users)
python tests/run_tests.py --scenario load

# Stress test (15 min, 100 users)
python tests/run_tests.py --scenario stress

# Soak test (30 min, sustained load)
python tests/run_tests.py --scenario soak

# Spike test (sudden bursts)
python tests/run_tests.py --scenario spike
```

### Analyze Results

```bash
python tests/analyze_results.py reports/load_test_YYYYMMDD_HHMMSS
```

**Documentation**:
- Quick Reference: `LOAD_TESTING_GUIDE.md`
- Detailed Guide: `tests/README.md`
- Metrics Explained: `tests/METRICS_EXPLAINED.md`
- Summary: `TESTING_SUMMARY.md`

**Key Metrics Measured**:
- TPS (Transactions Per Second)
- RPS (Requests Per Second)
- Average, Min, Max response times
- 95th and 99th percentile response times
- Success/Failure rates

## License

MIT License

## Support

For issues and questions:
- Create an issue on GitHub
- Check API documentation at `/api/v1/docs`

## Acknowledgments

- [Nanonets](https://huggingface.co/nanonets) for the OCR model
- [FastAPI](https://fastapi.tiangolo.com/) for the web framework
- [Hugging Face](https://huggingface.co/) for Transformers library