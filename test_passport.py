"""
Quick test script for passport OCR endpoint.

Usage:
    python test_passport.py path/to/passport.jpg
"""

import sys
import requests
from pathlib import Path
import json


def test_passport_ocr(image_path: str, api_url: str = "http://localhost:8000"):
    """Test the passport OCR endpoint."""
    
    # Check if file exists
    file_path = Path(image_path)
    if not file_path.exists():
        print(f"❌ Error: File not found: {image_path}")
        return False
    
    print(f"🛂 Testing Passport OCR")
    print(f"📁 Image: {file_path.name}")
    print(f"🌐 API: {api_url}")
    print("=" * 60)
    
    # Prepare request
    endpoint = f"{api_url}/api/v1/ocr/passport"
    
    try:
        with open(file_path, 'rb') as f:
            files = {'file': (file_path.name, f, 'image/jpeg')}
            
            print(f"\n📤 Sending request to {endpoint}...")
            response = requests.post(endpoint, files=files, timeout=60)
        
        # Check response
        if response.status_code == 200:
            result = response.json()
            
            print(f"\n✅ Success!")
            print(f"⏱️  Processing Time: {result['processing_time_ms']:.2f}ms")
            print(f"📄 Document Type: {result.get('document_type', 'N/A')}")
            print("\n📊 Extracted Data:")
            print("=" * 60)
            
            data = result['data']
            print(f"Passport Type:          {data.get('passport_type', 'N/A')}")
            print(f"Country Code:           {data.get('country_code', 'N/A')}")
            print(f"Passport Number:        {data.get('passport_number', 'N/A')}")
            print(f"Surname:                {data.get('surname', 'N/A')}")
            print(f"Given Name:             {data.get('given_name', 'N/A')}")
            print(f"Nationality:            {data.get('nationality', 'N/A')}")
            print(f"Date of Birth:          {data.get('date_of_birth', 'N/A')}")
            print(f"Sex:                    {data.get('sex', 'N/A')}")
            print(f"Place of Birth:         {data.get('place_of_birth', 'N/A')}")
            print(f"Date of Issue:          {data.get('date_of_issue', 'N/A')}")
            print(f"Date of Expiry:         {data.get('date_of_expiry', 'N/A')}")
            print(f"Issuing Authority:      {data.get('issuing_authority', 'N/A')}")
            print(f"Personal Number:        {data.get('personal_number', 'N/A')}")
            print(f"Previous Passport No:   {data.get('previous_passport_number', 'N/A')}")
            
            print("\n" + "=" * 60)
            print(f"💾 Full Response:")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            
            return True
        
        else:
            print(f"\n❌ Error: HTTP {response.status_code}")
            print(f"Response: {response.text}")
            return False
    
    except requests.exceptions.ConnectionError:
        print(f"\n❌ Error: Could not connect to API at {api_url}")
        print("Make sure the API server is running:")
        print("  uvicorn app.main:app --host 0.0.0.0 --port 8000")
        return False
    
    except requests.exceptions.Timeout:
        print(f"\n❌ Error: Request timed out")
        return False
    
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return False


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python test_passport.py <image_path> [api_url]")
        print("\nExample:")
        print("  python test_passport.py sample_images/passport.jpg")
        print("  python test_passport.py passport.jpg http://localhost:8000")
        sys.exit(1)
    
    image_path = sys.argv[1]
    api_url = sys.argv[2] if len(sys.argv) > 2 else "http://localhost:8000"
    
    # Test passport OCR
    success = test_passport_ocr(image_path, api_url)
    
    if success:
        print("\n" + "=" * 60)
        print("✅ Test completed successfully!")
    else:
        print("\n" + "=" * 60)
        print("❌ Test failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
