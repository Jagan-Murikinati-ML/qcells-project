# DI-925: IL PJM and TX ERS VPP Strategy - Battery Discharge Analysis

## 📁 Files in This Folder

### **Source Data Files**
- **`IL PJM and TX ERS Eligible Site List.xlsx`** - Original Excel file with IL and TX site lists
- **`IL-sites.csv`** - IL sites extracted from Excel (595 sites, tab-separated)
- **`TX-sites.csv`** - TX sites extracted from Excel (1,439 sites, tab-separated)
- **`IL_site_ids_only.txt`** - IL site IDs only (one per line, 595 sites)

### **Mapping Files**
- **`IL_account_mapping.csv`** - Maps AR Site ID to Account Number (TPO APP ID) for IL sites

### **Query Files**
- **`IL_QUERY.kql`** - KQL query to extract IL battery discharge data from Fabric (all 595 sites)

### **Processing Scripts**
- **`Load_IL_Results_to_Lakehouse.py`** - Python script to load query results to lakehouse
- **`Export_IL_Final_Results.py`** - Python script to join with account mapping and export final results

---

## 🚀 Workflow

### **For IL Sites (Complete)**
1. Run `IL_QUERY.kql` in Fabric production workspace
2. Export results to CSV
3. Run `Load_IL_Results_to_Lakehouse.py` to load data to lakehouse
4. Run `Export_IL_Final_Results.py` to join with account mapping and export final results

### **For TX Sites (Pending)**
1. Extract TX site IDs from `TX-sites.csv`
2. Create `TX_QUERY.kql` (similar to IL query)
3. Follow same workflow as IL

---

## 📊 Key Metrics

### **IL Sites**
- Total enrolled: 595 sites
- Query includes: All 595 sites
- Time period: March 2025 - February 2026 (12 months)
- Expected results: ~161K rows from ~543 sites with data

### **TX Sites**
- Total enrolled: 1,439 sites
- Status: Pending

---

## 📝 Notes

- All timestamps are in UTC
- Weekdays: Monday-Friday (1d..5d) = "Yes", Saturday-Sunday (0d,6d) = "No"
- Account Number = "App Number" column from Excel (format: APPTPO-XXXXXXXXXX)
- AR Site ID is the common key between Fabric data and Excel data

