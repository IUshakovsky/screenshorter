#!/usr/bin/env python3
"""
Test script for Screenshot API
"""
import requests
import json
import time
import os

BASE_URL = "http://localhost:8000"

# Get the directory where this script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TEST_OUTPUT_DIR = os.path.join(SCRIPT_DIR, "test_output")

def test_health_check():
    """Test health check endpoint"""
    print("Testing health check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200

def test_root_endpoint():
    """Test root endpoint"""
    print("\nTesting root endpoint...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200

def test_screenshot_get():
    """Test screenshot GET endpoint"""
    print("\nTesting screenshot GET endpoint...")
    params = {
        "url": "https://opensource.org", #"https://httpbin.org/html",
        "format": "png",
        "width": 800,
        "height": 600,
        "full_page": False
    }
    
    try:
        response = requests.get(f"{BASE_URL}/screenshot", params=params, timeout=30)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"Content-Type: {response.headers.get('content-type')}")
            print(f"Content-Length: {len(response.content)} bytes")
            
            # Save screenshot to file
            output_path = os.path.join(TEST_OUTPUT_DIR, "test_screenshot.png")
            with open(output_path, "wb") as f:
                f.write(response.content)
            print(f"Screenshot saved to {output_path}")
            return True
        else:
            print(f"Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

def test_screenshot_post():
    """Test screenshot POST endpoint"""
    print("\nTesting screenshot POST endpoint...")
    data = {
        "url": "https://opensource.org",
        "format": "png",
        "width": 1200,
        "height": 800,
        "full_page": True,
        "delay": 1000,
        "viewport": "desktop",
        "block_ads": False
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/screenshot", 
            json=data,
            timeout=30
        )
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"Content-Type: {response.headers.get('content-type')}")
            print(f"Content-Length: {len(response.content)} bytes")
            
            # Save screenshot to file
            output_path = os.path.join(TEST_OUTPUT_DIR, "test_screenshot_post.png")
            with open(output_path, "wb") as f:
                f.write(response.content)
            print(f"Screenshot saved to {output_path}")
            return True
        else:
            print(f"Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

def test_different_formats():
    """Test different output formats"""
    print("\nTesting different formats...")
    
    formats = ["png", "jpeg", "pdf"]
    results = {}
    
    for fmt in formats:
        print(f"\nTesting {fmt} format...")
        data = {
            "url": "https://opensource.org",
            "format": fmt,
            "width": 800,
            "height": 600
        }
        
        # Add PDF-specific quality settings
        if fmt == "pdf":
            data["pdf_scale"] = 1.0
            data["delay"] = 2000  # Extra delay for PDF to load fonts/images
        
        try:
            response = requests.post(
                f"{BASE_URL}/screenshot", 
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                filename = os.path.join(TEST_OUTPUT_DIR, f"test_screenshot.{fmt}")
                with open(filename, "wb") as f:
                    f.write(response.content)
                print(f"✓ {fmt} format works - saved to {filename}")
                results[fmt] = True
            else:
                print(f"✗ {fmt} format failed: {response.text}")
                results[fmt] = False
                
        except Exception as e:
            print(f"✗ {fmt} format error: {str(e)}")
            results[fmt] = False
    
    return results

def test_pdf_quality():
    """Test PDF generation with different quality settings"""
    print("\nTesting PDF quality settings...")
    
    test_cases = [
        {"name": "Standard PDF", "pdf_scale": 1.0, "width": 1200, "height": 800},
        {"name": "High Quality PDF", "pdf_scale": 1.5, "width": 1920, "height": 1080},
        {"name": "Full Page PDF", "pdf_scale": 1.0, "full_page": True, "width": 1200, "height": 800}
    ]
    
    results = {}
    
    for test_case in test_cases:
        print(f"\nTesting {test_case['name']}...")
        data = {
            "url": "https://opensource.org",
            "format": "pdf",
            "delay": 2000,  # Wait for resources to load
            **{k: v for k, v in test_case.items() if k != "name"}
        }
        
        try:
            response = requests.post(
                f"{BASE_URL}/screenshot", 
                json=data,
                timeout=45
            )
            
            if response.status_code == 200:
                filename = os.path.join(TEST_OUTPUT_DIR, f"test_{test_case['name'].lower().replace(' ', '_')}.pdf")
                with open(filename, "wb") as f:
                    f.write(response.content)
                print(f"✓ {test_case['name']} - saved to {filename}")
                print(f"  File size: {len(response.content)} bytes")
                results[test_case['name']] = True
            else:
                print(f"✗ {test_case['name']} failed: {response.text}")
                results[test_case['name']] = False
                
        except Exception as e:
            print(f"✗ {test_case['name']} error: {str(e)}")
            results[test_case['name']] = False
    
    return results

def test_basic_auth():
    """Test basic authentication with a protected site"""
    print("\nTesting Basic Authentication...")
    
    # Test with httpbin.org which provides a basic auth endpoint
    test_cases = [
        {
            "name": "Valid Credentials",
            "url": "https://httpbin.org/basic-auth/testuser/testpass",
            "username": "testuser",
            "password": "testpass",
            "should_succeed": True
        },
        {
            "name": "Invalid Credentials", 
            "url": "https://httpbin.org/basic-auth/testuser/testpass",
            "username": "wronguser",
            "password": "wrongpass",
            "should_succeed": False
        },
        {
            "name": "No Credentials",
            "url": "https://httpbin.org/basic-auth/testuser/testpass", 
            "username": None,
            "password": None,
            "should_succeed": False
        }
    ]
    
    results = {}
    
    for test_case in test_cases:
        print(f"\nTesting {test_case['name']}...")
        data = {
            "url": test_case["url"],
            "format": "png",
            "width": 800,
            "height": 600
        }
        
        # Add credentials if provided
        if test_case["username"] and test_case["password"]:
            data["username"] = test_case["username"]
            data["password"] = test_case["password"]
        
        try:
            response = requests.post(
                f"{BASE_URL}/screenshot", 
                json=data,
                timeout=30
            )
            
            success = response.status_code == 200
            expected = test_case["should_succeed"]
            
            if success == expected:
                print(f"✓ {test_case['name']} - behaved as expected")
                if success:
                    filename = os.path.join(TEST_OUTPUT_DIR, f"test_auth_{test_case['name'].lower().replace(' ', '_')}.png")
                    with open(filename, "wb") as f:
                        f.write(response.content)
                    print(f"  Screenshot saved to {filename}")
                results[test_case['name']] = True
            else:
                print(f"✗ {test_case['name']} - unexpected result (got {response.status_code})")
                results[test_case['name']] = False
                
        except Exception as e:
            print(f"✗ {test_case['name']} error: {str(e)}")
            results[test_case['name']] = False
    
    return results

def main():
    """Run all tests"""
    print("=== Screenshot API Test Suite ===\n")
    
    tests = [
        ("Health Check", test_health_check),
        ("Root Endpoint", test_root_endpoint),
        ("Screenshot GET", test_screenshot_get),
        ("Screenshot POST", test_screenshot_post),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"Test {test_name} failed with exception: {str(e)}")
            results[test_name] = False
        
        time.sleep(1)  # Brief pause between tests
    
    # Test formats
    format_results = test_different_formats()
    
    # Test PDF quality
    pdf_quality_results = test_pdf_quality()
    
    # Test basic authentication
    auth_results = test_basic_auth()
    
    # Summary
    print("\n=== Test Results Summary ===")
    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name}: {status}")
    
    print("\nFormat Tests:")
    for fmt, passed in format_results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{fmt.upper()}: {status}")
    
    print("\nPDF Quality Tests:")
    for test_name, passed in pdf_quality_results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name}: {status}")
    
    print("\nAuthentication Tests:")
    for test_name, passed in auth_results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name}: {status}")
    
    # Overall result
    all_passed = all(results.values()) and all(format_results.values()) and all(pdf_quality_results.values()) and all(auth_results.values())
    print(f"\nOverall: {'✓ ALL TESTS PASSED' if all_passed else '✗ SOME TESTS FAILED'}")

if __name__ == "__main__":
    main()

