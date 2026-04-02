"""
Quick script to check what files exist in Lakehouse
Run this in Fabric Notebook to see all available files
"""

import os
from notebookutils import mssparkutils

print("="*80)
print("CHECKING LAKEHOUSE FILES")
print("="*80)

# Check Files folder
print("\n📁 Files in 'Files/' folder:")
try:
    files_list = mssparkutils.fs.ls("Files/")
    for file in files_list:
        print(f"   - {file.name} ({file.size} bytes)")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Check Files/DI-925 folder
print("\n📁 Files in 'Files/DI-925/' folder:")
try:
    files_list = mssparkutils.fs.ls("Files/DI-925/")
    for file in files_list:
        print(f"   - {file.name} ({file.size} bytes)")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Search for account mapping files
print("\n🔍 Searching for 'account' files:")
try:
    # Check Files folder
    files_list = mssparkutils.fs.ls("Files/")
    account_files = [f for f in files_list if 'account' in f.name.lower()]
    if account_files:
        print("   Found in Files/:")
        for file in account_files:
            print(f"   - {file.name}")
    
    # Check Files/DI-925 folder
    try:
        files_list = mssparkutils.fs.ls("Files/DI-925/")
        account_files = [f for f in files_list if 'account' in f.name.lower()]
        if account_files:
            print("   Found in Files/DI-925/:")
            for file in account_files:
                print(f"   - {file.name}")
    except:
        pass
        
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "="*80)
print("✅ File check complete!")
print("="*80)

