"""
Test Different Authentication Methods
Tries multiple ways to encode the client secret
"""

import requests
import json
import base64

# The value Robin sent you (CORRECTED - includes jhs= at the end!)
CLIENT_VALUE = "tesla_secret_6ER-gTc8jorZm1Bw2es8SRPxuTv3dFPfoesiGkd1jhs="

print("="*70)
print("TESTING DIFFERENT AUTHENTICATION METHODS")
print("="*70)

# Method 1: Encode as "client_id:" (with colon)
print("\n" + "="*70)
print("METHOD 1: Encoding as 'client_id:' (with trailing colon)")
print("="*70)
encoded_1 = base64.b64encode(f"{CLIENT_VALUE}:".encode()).decode()
print(f"Encoded: {encoded_1}")

url = "https://gridlogic-api.sn.tesla.services/v1/auth/token"
headers_1 = {'Authorization': f'Basic {encoded_1}'}
data = {'grant_type': 'client_credentials'}

try:
    response_1 = requests.post(url, headers=headers_1, data=data)
    print(f"Status Code: {response_1.status_code}")
    print(f"Response: {response_1.text}")
    
    if response_1.status_code == 200:
        print("✅ METHOD 1 WORKS!")
        token_data = response_1.json()
        print(json.dumps(token_data, indent=2))
        exit(0)
    else:
        print("❌ Method 1 failed")
except Exception as e:
    print(f"❌ Error: {e}")

# Method 2: Use the value directly (maybe it's already Base64?)
print("\n" + "="*70)
print("METHOD 2: Using value directly (assuming it's already Base64)")
print("="*70)
print(f"Value: {CLIENT_VALUE}")

headers_2 = {'Authorization': f'Basic {CLIENT_VALUE}'}

try:
    response_2 = requests.post(url, headers=headers_2, data=data)
    print(f"Status Code: {response_2.status_code}")
    print(f"Response: {response_2.text}")
    
    if response_2.status_code == 200:
        print("✅ METHOD 2 WORKS!")
        token_data = response_2.json()
        print(json.dumps(token_data, indent=2))
        exit(0)
    else:
        print("❌ Method 2 failed")
except Exception as e:
    print(f"❌ Error: {e}")

# Method 3: Encode without colon
print("\n" + "="*70)
print("METHOD 3: Encoding without colon")
print("="*70)
encoded_3 = base64.b64encode(CLIENT_VALUE.encode()).decode()
print(f"Encoded: {encoded_3}")

headers_3 = {'Authorization': f'Basic {encoded_3}'}

try:
    response_3 = requests.post(url, headers=headers_3, data=data)
    print(f"Status Code: {response_3.status_code}")
    print(f"Response: {response_3.text}")
    
    if response_3.status_code == 200:
        print("✅ METHOD 3 WORKS!")
        token_data = response_3.json()
        print(json.dumps(token_data, indent=2))
        exit(0)
    else:
        print("❌ Method 3 failed")
except Exception as e:
    print(f"❌ Error: {e}")

# Method 4: Maybe it's client_id:client_secret format
print("\n" + "="*70)
print("METHOD 4: Trying as 'value:value' (client_id:client_secret)")
print("="*70)
encoded_4 = base64.b64encode(f"{CLIENT_VALUE}:{CLIENT_VALUE}".encode()).decode()
print(f"Encoded: {encoded_4}")

headers_4 = {'Authorization': f'Basic {encoded_4}'}

try:
    response_4 = requests.post(url, headers=headers_4, data=data)
    print(f"Status Code: {response_4.status_code}")
    print(f"Response: {response_4.text}")
    
    if response_4.status_code == 200:
        print("✅ METHOD 4 WORKS!")
        token_data = response_4.json()
        print(json.dumps(token_data, indent=2))
        exit(0)
    else:
        print("❌ Method 4 failed")
except Exception as e:
    print(f"❌ Error: {e}")

# Summary
print("\n" + "="*70)
print("SUMMARY")
print("="*70)
print("❌ None of the methods worked!")
print("\n💡 NEXT STEPS:")
print("1. Check Robin's email again - look for:")
print("   - A separate 'client_id' and 'client_secret'")
print("   - A Base64 encoded string (long random characters)")
print("   - Any additional authentication instructions")
print("\n2. The value you have might be incomplete")
print("   - Ask Robin: 'Is this the complete client secret?'")
print("   - Ask Robin: 'Do I need both client_id and client_secret?'")
print("\n3. Share the exact email content from Robin (without sensitive data)")
print("="*70)

