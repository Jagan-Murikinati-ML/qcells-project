"""
Check your current public IP address
This is what Tesla API sees
"""

import requests

print("="*70)
print("CHECKING YOUR PUBLIC IP ADDRESS")
print("="*70)

try:
    # Method 1: ipify
    print("\nMethod 1: Using ipify.org")
    response1 = requests.get('https://api.ipify.org?format=json', timeout=5)
    if response1.status_code == 200:
        ip1 = response1.json().get('ip')
        print(f"Your IP: {ip1}")
    else:
        print("Failed to get IP from ipify")
except Exception as e:
    print(f"Error: {e}")

try:
    # Method 2: httpbin
    print("\nMethod 2: Using httpbin.org")
    response2 = requests.get('https://httpbin.org/ip', timeout=5)
    if response2.status_code == 200:
        ip2 = response2.json().get('origin')
        print(f"Your IP: {ip2}")
    else:
        print("Failed to get IP from httpbin")
except Exception as e:
    print(f"Error: {e}")

print("\n" + "="*70)
print("SHARE THIS IP WITH ROBIN")
print("="*70)
print("\nAsk Robin to verify this IP is whitelisted for Tesla API access.")
print("="*70)

