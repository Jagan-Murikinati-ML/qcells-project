"""
Test Authentication with Client ID and Client Secret
"""

import requests
import json
import base64

# From Robin
CLIENT_ID = "dfec2bc5-09e7-49c1-85d1-41c257d37e53"
CLIENT_SECRET = "tesla_secret_6ER-gTc8jorZm1Bw2es8SRPxuTv3dFPfoesiGkd1jhs="

print("="*70)
print("TESLA API AUTHENTICATION TEST")
print("="*70)
print(f"\nClient ID: {CLIENT_ID}")
print(f"Client Secret: {CLIENT_SECRET}")

# Encode as client_id:client_secret
credentials = f"{CLIENT_ID}:{CLIENT_SECRET}"
encoded = base64.b64encode(credentials.encode()).decode()

print(f"\nEncoded (Base64): {encoded[:50]}...")

# Test Authentication
print("\n" + "="*70)
print("TESTING AUTHENTICATION")
print("="*70)

url = "https://gridlogic-api.sn.tesla.services/v1/auth/token"
headers = {
    'Authorization': f'Basic {encoded}'
}
data = {
    'grant_type': 'client_credentials'
}

print(f"\nURL: {url}")
print(f"Authorization: Basic {encoded[:30]}...")
print(f"Grant Type: client_credentials")
print("\nSending request...")

try:
    response = requests.post(url, headers=headers, data=data)
    
    print(f"\nStatus Code: {response.status_code}")
    
    if response.status_code == 200:
        print("\n🎉 SUCCESS! Authentication worked!")
        token_data = response.json()
        print(f"\nResponse:")
        print(json.dumps(token_data, indent=2))
        
        access_token = token_data.get('access_token')
        expires_in = token_data.get('expires_in', 'unknown')
        
        print(f"\n✅ Access Token (first 50 chars): {access_token[:50]}...")
        print(f"⏰ Expires in: {expires_in} seconds")
        
        # Test the token with Groups API
        print("\n" + "="*70)
        print("TESTING ACCESS TOKEN - Getting Groups")
        print("="*70)
        
        groups_url = "https://gridlogic-api.sn.tesla.services/v2/asset/groups"
        groups_headers = {
            'Authorization': f'Bearer {access_token}'
        }
        
        print(f"\nURL: {groups_url}")
        print("Sending request...")
        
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
                groups = groups_data.get('data', [])
                print(f"\n📊 Total groups found: {len(groups)}")
                
                # Show group IDs
                if groups and len(groups) > 0:
                    print("\n🔍 Available Groups:")
                    for i, group in enumerate(groups[:5]):  # Show first 5
                        if isinstance(group, dict):
                            group_id = group.get('id', 'N/A')
                            group_name = group.get('name', 'N/A')
                            print(f"  {i+1}. ID: {group_id}, Name: {group_name}")
                    if len(groups) > 5:
                        print(f"  ... and {len(groups) - 5} more groups")
        else:
            print("❌ Token test failed")
            print(f"Response: {groups_response.text}")
        
        print("\n" + "="*70)
        print("🎉 AUTHENTICATION SUCCESSFUL!")
        print("="*70)
        print("\n✅ Your credentials are VALID!")
        print("✅ You can now proceed with data extraction!")
        print("\n📝 Next steps:")
        print("1. Update test_tesla_api.py with CLIENT_ID and CLIENT_SECRET")
        print("2. Update tesla_data_extraction.py with CLIENT_ID and CLIENT_SECRET")
        print("3. Run: python test_tesla_api.py")
        print("="*70)
        
        # Save credentials for Postman
        print("\n" + "="*70)
        print("FOR POSTMAN:")
        print("="*70)
        print(f"Authorization: Basic {encoded}")
        print("\nOr use Basic Auth tab:")
        print(f"  Username: {CLIENT_ID}")
        print(f"  Password: {CLIENT_SECRET}")
        print("="*70)
        
    else:
        print("\n❌ FAILED! Authentication didn't work")
        print(f"\nResponse: {response.text}")
        
except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")

