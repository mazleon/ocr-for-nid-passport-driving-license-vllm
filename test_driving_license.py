"""
Quick test script for driving license OCR endpoint.

Usage:
    python test_driving_license.py path/to/driving_license.jpg
"""

import sys
import requests
from pathlib import Path
import json


def test_driving_license_ocr(image_path: str, api_url: str = "http://localhost:8000"):
    """Test the driving license OCR endpoint."""
    
    # Check if file exists
    file_path = Path(image_path)
    if not file_path.exists():
        print(f"❌ Error: File not found: {image_path}")
        return False
    
    print(f"🚗 Testing Driving License OCR")
    print(f"📁 Image: {file_path.name}")
    print(f"🌐 API: {api_url}")
    print("=" * 60)
    
    # Prepare request
    endpoint = f"{api_url}/api/v1/ocr/driving-license"
    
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
            print(f"Name (EN):              {data.get('name_en', 'N/A')}")
            print(f"Name (BN):              {data.get('name_bn', 'N/A')}")
            print(f"Father/Husband (EN):    {data.get('father_or_husband_name_en', 'N/A')}")
            print(f"Father/Husband (BN):    {data.get('father_or_husband_name_bn', 'N/A')}")
            print(f"Date of Birth:          {data.get('date_of_birth', 'N/A')}")
            print(f"Blood Group:            {data.get('blood_group', 'N/A')}")
            print(f"License Number:         {data.get('license_number', 'N/A')}")
            print(f"Issue Date:             {data.get('issue_date', 'N/A')}")
            print(f"Validity Date:          {data.get('validity_date', 'N/A')}")
            print(f"Issuing Authority:      {data.get('issuing_authority', 'N/A')}")
            print(f"Vehicle Categories:     {', '.join(data.get('vehicle_categories', []))}")
            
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


def test_nid_ocr(image_path: str, api_url: str = "http://localhost:8000"):
    """Test the NID OCR endpoint for comparison."""
    
    file_path = Path(image_path)
    if not file_path.exists():
        print(f"❌ Error: File not found: {image_path}")
        return False
    
    print(f"\n🆔 Testing NID OCR (for comparison)")
    print(f"📁 Image: {file_path.name}")
    print("=" * 60)
    
    endpoint = f"{api_url}/api/v1/ocr"
    
    try:
        with open(file_path, 'rb') as f:
            files = {'file': (file_path.name, f, 'image/jpeg')}
            response = requests.post(endpoint, files=files, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Success!")
            print(f"⏱️  Processing Time: {result['processing_time_ms']:.2f}ms")
            print(f"📊 Extracted Data: {json.dumps(result['data'], indent=2, ensure_ascii=False)}")
            return True
        else:
            print(f"❌ Error: HTTP {response.status_code}")
            return False
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python test_driving_license.py <image_path> [api_url]")
        print("\nExample:")
        print("  python test_driving_license.py sample_images/driving_license.jpg")
        print("  python test_driving_license.py driving_license.jpg http://localhost:8000")
        sys.exit(1)
    
    image_path = sys.argv[1]
    api_url = sys.argv[2] if len(sys.argv) > 2 else "http://localhost:8000"
    
    # Test driving license OCR
    success = test_driving_license_ocr(image_path, api_url)
    
    if success:
        print("\n" + "=" * 60)
        print("✅ Test completed successfully!")
    else:
        print("\n" + "=" * 60)
        print("❌ Test failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
