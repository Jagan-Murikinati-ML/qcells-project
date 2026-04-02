# ============================================================================
# Generate Complete TX KQL Query with All 1,438 Sites
# ============================================================================

print("=" * 80)
print("GENERATING TX_QUERY.KQL WITH ALL 1,438 SITES")
print("=" * 80)

# Read TX site IDs
with open('DI-925/TX_site_ids_only.txt', 'r') as f:
    site_ids = [line.strip() for line in f if line.strip()]

print(f"\n✓ Loaded {len(site_ids)} TX site IDs")

# Format as KQL dynamic array
kql_sites = ',\n        '.join([f'"{site_id}"' for site_id in site_ids])

# Read the template
with open('DI-925/TX_QUERY.kql', 'r', encoding='utf-8') as f:
    query_template = f.read()

# Replace placeholder with actual sites
complete_query = query_template.replace(
    'let txSites = dynamic([\n    "PLACEHOLDER"\n]);',
    f'let txSites = dynamic([\n        {kql_sites}\n    ]);'
)

# Save complete query
with open('DI-925/TX_QUERY.kql', 'w', encoding='utf-8') as f:
    f.write(complete_query)

print(f"✓ Generated TX_QUERY.kql with {len(site_ids)} sites")
print(f"✓ First 5 sites: {site_ids[:5]}")
print(f"✓ Last 5 sites: {site_ids[-5:]}")

print("\n" + "=" * 80)
print("✅ TX_QUERY.KQL IS READY!")
print("=" * 80)
print("\nNext steps:")
print("1. Open Fabric Eventhouse")
print("2. Copy TX_QUERY.kql content")
print("3. Paste and run in KQL query editor")
print("4. Export results to CSV")
print("=" * 80)

