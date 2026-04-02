"""
Convert JSON extraction results to wide format CSV
Reads all 12 monthly JSON files and creates a single CSV file in pivot table format
"""

import json
import pandas as pd
import os
import logging
from datetime import datetime

# Load configuration
with open('config_wide_format.json', 'r') as f:
    config = json.load(f)

JSON_OUTPUT_DIR = config['output']['json_dir']
CSV_OUTPUT_DIR = config['output']['csv_dir']
CSV_FILENAME = config['output']['csv_filename']
LOG_DIR = config['output']['log_dir']
YEAR = config['extraction']['year']
START_MONTH = config['extraction']['start_month']
END_MONTH = config['extraction']['end_month']

# Setup logging
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
log_file = os.path.join(LOG_DIR, f'conversion_{timestamp}.log')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)


def read_month_json(year, month):
    """
    Read JSON file for a specific month
    
    Args:
        year: Year (e.g., 2025)
        month: Month number (1-12)
    
    Returns:
        list: Extraction results or empty list if file not found
    """
    month_names = [
        'january', 'february', 'march', 'april', 'may', 'june',
        'july', 'august', 'september', 'october', 'november', 'december'
    ]
    
    month_name = month_names[month - 1]
    json_file = os.path.join(JSON_OUTPUT_DIR, f'{month_name}_{year}_extraction.json')
    
    try:
        with open(json_file, 'r') as f:
            data = json.load(f)
        logging.info(f"[OK] Read {len(data)} records from {month_name}_{year}_extraction.json")
        return data
    except FileNotFoundError:
        logging.warning(f"[WARN] File not found: {json_file}")
        return []
    except Exception as e:
        logging.error(f"[ERROR] Error reading {json_file}: {e}")
        return []


def convert_to_wide_format(year, start_month, end_month):
    """
    Convert all monthly JSON files to wide format DataFrame
    
    Args:
        year: Year (e.g., 2025)
        start_month: Start month (1-12)
        end_month: End month (1-12)
    
    Returns:
        pd.DataFrame: Wide format DataFrame
    """
    logging.info("\n" + "="*80)
    logging.info("CONVERTING JSON TO WIDE FORMAT CSV")
    logging.info("="*80)
    
    # Dictionary to store all data: {site_id: {month: production_kwh}}
    all_data = {}
    
    # Read all monthly JSON files
    for month in range(start_month, end_month + 1):
        results = read_month_json(year, month)
        
        for record in results:
            site_id = record.get('site_id')
            status = record.get('status')
            
            if site_id not in all_data:
                all_data[site_id] = {}
            
            # Only include production value if status is 'success' or 'no_production'
            if status == 'success':
                production_kwh = record.get('monthly_production_kwh')
                all_data[site_id][month] = production_kwh
            elif status == 'no_production':
                # Zero production (not empty)
                all_data[site_id][month] = 0.0
            else:
                # For errors, no_content, etc., leave empty (None)
                all_data[site_id][month] = None

    logging.info(f"\n[OK] Processed {len(all_data)} unique sites")

    # Create column headers
    month_abbrev = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                    'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    
    columns = ['siteid']
    for month in range(start_month, end_month + 1):
        col_name = f"25-{month_abbrev[month - 1]}"
        columns.append(col_name)
    
    # Build rows
    rows = []
    for site_id in sorted(all_data.keys()):
        row = {'siteid': site_id}
        
        for month in range(start_month, end_month + 1):
            col_name = f"25-{month_abbrev[month - 1]}"
            production = all_data[site_id].get(month)
            
            # Keep None as empty cell, but include 0.0 for zero production
            if production is not None:
                row[col_name] = production
            else:
                row[col_name] = None
        
        rows.append(row)
    
    # Create DataFrame
    df = pd.DataFrame(rows, columns=columns)

    logging.info(f"[OK] Created DataFrame with {len(df)} rows and {len(df.columns)} columns")

    return df


def save_to_csv(df, output_file):
    """
    Save DataFrame to CSV file
    
    Args:
        df: pandas DataFrame
        output_file: Output CSV file path
    """
    try:
        df.to_csv(output_file, index=False, na_rep='')
        logging.info(f"[OK] Saved to: {output_file}")

        # Print summary statistics
        logging.info("\n" + "="*80)
        logging.info("CSV FILE SUMMARY")
        logging.info("="*80)
        logging.info(f"File: {output_file}")
        logging.info(f"Rows: {len(df)} (sites)")
        logging.info(f"Columns: {len(df.columns)} (siteid + {len(df.columns) - 1} months)")
        
        # Count non-empty cells per month
        logging.info("\nData availability per month:")
        for col in df.columns[1:]:  # Skip 'siteid' column
            non_empty = df[col].notna().sum()
            percentage = (non_empty / len(df)) * 100
            logging.info(f"  {col}: {non_empty}/{len(df)} sites ({percentage:.1f}%)")
        
        logging.info("="*80)

    except Exception as e:
        logging.error(f"[ERROR] Failed to save CSV: {e}")


def main():
    """Main execution function"""
    
    logging.info("="*80)
    logging.info("JSON TO WIDE FORMAT CSV CONVERSION")
    logging.info("="*80)
    logging.info(f"Year: {YEAR}")
    logging.info(f"Months: {START_MONTH} to {END_MONTH}")
    logging.info(f"Output file: {CSV_FILENAME}")
    logging.info("="*80)
    
    # Convert to wide format
    df = convert_to_wide_format(YEAR, START_MONTH, END_MONTH)
    
    # Save to CSV
    output_file = os.path.join(CSV_OUTPUT_DIR, CSV_FILENAME)
    save_to_csv(df, output_file)

    logging.info("\n[OK] CONVERSION COMPLETE!")
    logging.info(f"Output: {output_file}")


if __name__ == "__main__":
    main()
