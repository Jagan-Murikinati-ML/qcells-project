"""
Quick Authentication Test
Tests if your client secret works
"""

import requests
import json

# Your client secret from Robin
CLIENT_SECRET = "tesla_secret_6ER-gTc8jorZm1Bw2es8SRPxuTv3dFPfoesiGkd1"

# Base64 encode the client secret for Basic Auth
import base64
encoded_secret = base64.b64encode(f"{CLIENT_SECRET}:".encode()).decode()

print("\n💡 FOR POSTMAN:")
print("="*70)
print("Copy this Base64 value for manual header method:")
print(f"Authorization: Basic {encoded_secret}")
print("="*70)

print("="*70)
print("TESLA API AUTHENTICATION TEST")
print("="*70)
print(f"\nClient Secret: {CLIENT_SECRET}")
print(f"Base64 Encoded: {encoded_secret}")

# Step 1: Get Access Token
print("\n" + "="*70)
print("STEP 1: Getting Access Token")
print("="*70)

url = "https://gridlogic-api.sn.tesla.services/v1/auth/token"
headers = {
    'Authorization': f'Basic {encoded_secret}'
}
data = {
    'grant_type': 'client_credentials'
}

print(f"\nURL: {url}")
print(f"Authorization: Basic {encoded_secret[:30]}...")
print(f"Grant Type: client_credentials")
print("\nSending request...")

try:
    response = requests.post(url, headers=headers, data=data)
    
    print(f"\nStatus Code: {response.status_code}")
    
    if response.status_code == 200:
        print("✅ SUCCESS! Authentication worked!")
        token_data = response.json()
        print(f"\nResponse:")
        print(json.dumps(token_data, indent=2))
        
        access_token = token_data.get('access_token')
        expires_in = token_data.get('expires_in', 'unknown')
        
        print(f"\n🔑 Access Token (first 50 chars): {access_token[:50]}...")
        print(f"⏰ Expires in: {expires_in} seconds")
        
        # Step 2: Test the token with a simple API call
        print("\n" + "="*70)
        print("STEP 2: Testing Access Token with Groups API")
        print("="*70)
        
        groups_url = "https://gridlogic-api.sn.tesla.services/v2/asset/groups"
        groups_headers = {
            'Authorization': f'Bearer {access_token}'
        }
        
        print(f"\nURL: {groups_url}")
        print(f"Authorization: Bearer {access_token[:30]}...")
        print("\nSending request...")
        
        groups_response = requests.get(groups_url, headers=groups_headers)
        
        print(f"\nStatus Code: {groups_response.status_code}")
        
        if groups_response.status_code == 200:
            print("✅ SUCCESS! Token works!")
            groups_data = groups_response.json()
            
            # Pretty print response (truncated)
            response_str = json.dumps(groups_data, indent=2)
            if len(response_str) > 1000:
                print(f"\nResponse (first 1000 chars):")
                print(response_str[:1000] + "...")
            else:
                print(f"\nResponse:")
                print(response_str)
            
            # Count groups
            if isinstance(groups_data, dict) and 'data' in groups_data:
                group_count = len(groups_data.get('data', []))
                print(f"\n📊 Total groups found: {group_count}")
        else:
            print("❌ FAILED! Token doesn't work")
            print(f"Response: {groups_response.text}")
        
        print("\n" + "="*70)
        print("SUMMARY")
        print("="*70)
        print("✅ Your client secret is VALID!")
        print("✅ You can now use it in the main scripts")
        print("\nNext steps:")
        print("1. Update test_tesla_api.py with CLIENT_SECRET")
        print("2. Run: python test_tesla_api.py")
        print("="*70)
        
    else:
        print("❌ FAILED! Authentication didn't work")
        print(f"\nResponse: {response.text}")
        print("\nPossible issues:")
        print("- Client secret is incorrect")
        print("- VPN required (check with Robin)")
        print("- Client credentials expired")
        
except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")
    print("\nPossible issues:")
    print("- No internet connection")
    print("- VPN required")
    print("- Firewall blocking request")

