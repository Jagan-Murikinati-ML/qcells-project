"""
Convert Tesla API JSON extraction results to CSV format
Converts JSON output from extraction scripts to the required CSV format for Sanjeev's team

Usage:
    python convert_json_to_csv.py <input_json_file>
    
Example:
    python convert_json_to_csv.py january_2025_extraction_20260119_163510.json
"""

import json
import csv
import sys
from datetime import datetime
import os


def convert_json_to_csv(json_file_path):
    """
    Convert JSON extraction results to CSV format
    
    Args:
        json_file_path: Path to the JSON file
        
    Returns:
        Path to the created CSV file
    """
    # Read JSON file
    print(f"Reading JSON file: {json_file_path}")
    with open(json_file_path, 'r') as f:
        data = json.load(f)

    print(f"Loaded {len(data)} records from JSON")

    # Generate output CSV filename with simple naming convention
    # Extract month/year from first record if available
    if data and len(data) > 0:
        first_record = data[0]
        year = first_record.get('year', 2025)
        month = first_record.get('month', 1)
        month_name = first_record.get('month_name', 'january').lower()
        csv_file_path = f"{month_name}_{year}_tesla_energy_production.csv"
    else:
        # Fallback to original naming if no data
        base_name = os.path.splitext(json_file_path)[0]
        csv_file_path = f"{base_name}.csv"
    
    # CSV column headers
    headers = [
        'site_id',
        'year',
        'month',
        'start_value_kwh',
        'end_value_kwh',
        'start_timestamp',
        'end_timestamp',
        'status',
        'message'
    ]
    
    # Open CSV file for writing
    with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=headers)
        writer.writeheader()
        
        # Process each record
        success_count = 0
        no_content_count = 0
        error_count = 0
        
        for record in data:
            site_id = record.get('site_id', '')
            year = record.get('year', '')
            month = record.get('month', '')
            status = record.get('status', '')
            original_message = record.get('message', '')
            
            # Initialize CSV row
            csv_row = {
                'site_id': site_id,
                'year': year,
                'month': month,
                'start_value_kwh': '',
                'end_value_kwh': '',
                'start_timestamp': '',
                'end_timestamp': '',
                'status': '',
                'message': ''
            }
            
            # Handle different statuses
            if status in ['success', 'no_production']:
                # Convert Wh to kWh
                # Use None as default to distinguish from 0.0
                first_value = record.get('first_value')
                last_value = record.get('last_value')

                # Handle zero values correctly (0.0 is valid, None/missing is empty)
                if first_value is not None:
                    csv_row['start_value_kwh'] = round(first_value / 1000, 3)
                else:
                    csv_row['start_value_kwh'] = ''

                if last_value is not None:
                    csv_row['end_value_kwh'] = round(last_value / 1000, 3)
                else:
                    csv_row['end_value_kwh'] = ''

                csv_row['start_timestamp'] = record.get('first_timestamp', '')
                csv_row['end_timestamp'] = record.get('last_timestamp', '')
                csv_row['status'] = 'success'
                csv_row['message'] = ''
                success_count += 1
                
            elif status in ['no_content', 'no_data', 'no_data_points']:
                # No data available - empty values
                csv_row['status'] = 'no_content'
                csv_row['message'] = 'No data available'
                no_content_count += 1
                
            elif status == 'error':
                # API error - empty values with error message
                csv_row['status'] = 'error'
                csv_row['message'] = original_message if original_message else 'API request failed'
                error_count += 1
                
            else:
                # Unknown status - treat as error
                csv_row['status'] = 'error'
                csv_row['message'] = f'Unknown status: {status}'
                error_count += 1
            
            # Write row to CSV
            writer.writerow(csv_row)
    
    # Print summary
    print(f"\n{'='*70}")
    print(f"CONVERSION SUMMARY")
    print(f"{'='*70}")
    print(f"Total records processed: {len(data)}")
    print(f"  - Success: {success_count}")
    print(f"  - No content: {no_content_count}")
    print(f"  - Errors: {error_count}")
    print(f"{'='*70}")
    print(f"\nCSV file created: {csv_file_path}")
    
    return csv_file_path


def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("Usage: python convert_json_to_csv.py <input_json_file>")
        print("\nExample:")
        print("  python convert_json_to_csv.py january_2025_extraction_20260119_163510.json")
        sys.exit(1)
    
    json_file = sys.argv[1]
    
    # Check if file exists
    if not os.path.exists(json_file):
        print(f"Error: File not found: {json_file}")
        sys.exit(1)
    
    # Convert JSON to CSV
    try:
        csv_file = convert_json_to_csv(json_file)
        print(f"\n✅ Conversion complete!")
        print(f"📄 CSV file: {csv_file}")
    except Exception as e:
        print(f"\n❌ Error during conversion: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

