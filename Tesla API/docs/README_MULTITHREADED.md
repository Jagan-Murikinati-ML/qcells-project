# 🚀 Tesla Energy Production - Multithreaded Extraction Guide

**Script:** `extract_all_months_2025_multithreaded.py`  
**Config:** `config_multithreaded.json`  
**Purpose:** Extract Tesla solar energy production data using multithreading for 10x speed improvement  
**Date:** 2026-01-21

---

## ⚡ Speed Comparison

| Version | Time per Month | Time for 12 Months |
|---------|----------------|-------------------|
| **Sequential** | ~22 minutes | ~4.4 hours |
| **Multithreaded (10 threads)** | ~2.5 minutes | **~30 minutes** ⚡ |

**Speed improvement: 10x faster!** 🚀

---

## 🎯 Quick Start

### **Run the Multithreaded Script (All 12 Months):**

```bash
python extract_all_months_2025_multithreaded.py
```

**What it does:**
- Extracts data for January - December 2025
- Uses 10 threads (parallel processing)
- Processes all 791 sites
- Takes ~30 minutes (instead of 4.4 hours!)

---

## ⚙️ Configuration

### **Edit `config_multithreaded.json` to Change Settings**

**DO NOT edit the Python script!** All settings are in `config_multithreaded.json`.

---

### **Default Configuration:**

```json
{
  "extraction": {
    "year": 2025,
    "start_month": 1,
    "end_month": 12,
    "start_index": 0
  },
  "multithreading": {
    "enabled": true,
    "max_workers": 10,
    "rate_limit_per_second": 10
  }
}
```

---

## 🔧 Common Configurations

### **Example 1: Extract Only January (Test Run)**

**Edit `config_multithreaded.json`:**
```json
{
  "extraction": {
    "start_month": 1,
    "end_month": 1
  },
  "multithreading": {
    "max_workers": 10
  }
}
```

**Run:**
```bash
python extract_all_months_2025_multithreaded.py
```

**Time:** ~2.5 minutes  
**Output:** `output/json/january_2025_extraction.json`

---

### **Example 2: Conservative (5 Threads)**

**For first-time use, start with fewer threads:**

```json
{
  "multithreading": {
    "max_workers": 5
  }
}
```

**Time:** ~5 minutes per month (~1 hour for 12 months)  
**Risk:** Very low (conservative approach)

---

### **Example 3: Aggressive (20 Threads)**

**If 10 threads work well, try more:**

```json
{
  "multithreading": {
    "max_workers": 20
  }
}
```

**Time:** ~1.5 minutes per month (~18 minutes for 12 months)  
**Risk:** Medium (watch for rate limiting)

---

### **Example 4: Extract Q1 Only (Jan-Mar)**

```json
{
  "extraction": {
    "start_month": 1,
    "end_month": 3
  }
}
```

**Time:** ~7.5 minutes (3 months × 2.5 min)

---

## 📂 Output Files

### **Same as Sequential Version:**

```
output/
├── json/
│   ├── january_2025_extraction.json
│   ├── february_2025_extraction.json
│   └── ... (12 files)
│
└── csv/ (after conversion)
    ├── january_2025_tesla_energy_production.csv
    └── ... (12 files)

logs/
└── all_months_multithreaded_20260121_1100.log
```

---

## 🔍 How Multithreading Works

### **Sequential (Old Way):**
```
Site 1 → Wait 1.5s → Site 2 → Wait 1.5s → Site 3 → ...
Total: 791 × 1.5s = ~20 minutes
```

### **Multithreaded (New Way - 10 Threads):**
```
Thread 1: Sites 1, 11, 21, 31, ... (79 sites) → 2.5 min
Thread 2: Sites 2, 12, 22, 32, ... (79 sites) → 2.5 min
Thread 3: Sites 3, 13, 23, 33, ... (79 sites) → 2.5 min
...
Thread 10: Sites 10, 20, 30, ... (79 sites) → 2.5 min

All threads run in parallel!
Total: ~2.5 minutes
```

**10 threads = 10x faster!** ⚡

---

## ✅ Key Features

1. ✅ **Thread-safe token management** - Uses `threading.Lock()` to prevent race conditions
2. ✅ **Parallel processing** - Uses `ThreadPoolExecutor` for concurrent API calls
3. ✅ **Same output format** - Compatible with existing CSV conversion script
4. ✅ **Progress tracking** - Real-time logging of completed sites
5. ✅ **Error handling** - Handles 204, 401, 429, timeouts gracefully
6. ✅ **Configurable** - Easy to adjust thread count

---

## 📊 Performance Metrics

### **Expected Time (10 Threads):**

| Scope | Sites | Time |
|-------|-------|------|
| 1 month | 791 | ~2.5 minutes |
| 3 months (Q1) | 791 × 3 | ~7.5 minutes |
| 6 months | 791 × 6 | ~15 minutes |
| 12 months (full year) | 791 × 12 | **~30 minutes** |

---

## 🚨 Troubleshooting

### **Issue 1: 429 Errors (Rate Limiting)**

**Symptom:** Seeing "429 Too Many Requests" errors

**Solution:** Reduce thread count
```json
{
  "multithreading": {
    "max_workers": 5
  }
}
```

---

### **Issue 2: Slower Than Expected**

**Possible causes:**
- Network is slow
- Tesla API is slow
- Too many threads (overhead)

**Solution:** Try different thread counts (5, 10, 15, 20)

---

### **Issue 3: Authentication Errors**

**Symptom:** "auth_failed" status

**Solution:** Check credentials in `config_multithreaded.json`

---

## 🔄 Convert to CSV

**Same as before:**

```bash
python convert_json_to_csv.py output/json/january_2025_extraction.json
python convert_json_to_csv.py output/json/february_2025_extraction.json
# ... etc
```

---

## 📋 Comparison: Sequential vs Multithreaded

| Aspect | Sequential | Multithreaded (10 threads) |
|--------|-----------|---------------------------|
| **Script** | `extract_all_months_2025.py` | `extract_all_months_2025_multithreaded.py` |
| **Config** | `config.json` | `config_multithreaded.json` |
| **Time (1 month)** | ~22 minutes | ~2.5 minutes ⚡ |
| **Time (12 months)** | ~4.4 hours | ~30 minutes ⚡ |
| **API calls** | 791 per month | 791 per month (same) |
| **Complexity** | Simple | Moderate |
| **Risk** | Very low | Low |
| **Output** | Same format | Same format |

---

## 🎯 Recommended Workflow

### **Step 1: Test with January (5 threads)**

**Edit `config_multithreaded.json`:**
```json
{
  "extraction": {
    "start_month": 1,
    "end_month": 1
  },
  "multithreading": {
    "max_workers": 5
  }
}
```

**Run:**
```bash
python extract_all_months_2025_multithreaded.py
```

**Expected time:** ~5 minutes

---

### **Step 2: If Successful, Increase to 10 Threads**

**Edit `config_multithreaded.json`:**
```json
{
  "multithreading": {
    "max_workers": 10
  }
}
```

**Run January again:**
```bash
python extract_all_months_2025_multithreaded.py
```

**Expected time:** ~2.5 minutes

---

### **Step 3: Run All 12 Months**

**Edit `config_multithreaded.json`:**
```json
{
  "extraction": {
    "start_month": 1,
    "end_month": 12
  }
}
```

**Run:**
```bash
python extract_all_months_2025_multithreaded.py
```

**Expected time:** ~30 minutes

---

## 🔧 Thread Count Guide

### **How Many Threads Should You Use?**

| Threads | Time per Month | Time for 12 Months | Risk Level | When to Use |
|---------|----------------|-------------------|------------|-------------|
| **5** | ~5 min | ~1 hour | Very Low | First-time use, testing |
| **10** | ~2.5 min | ~30 min | Low | **Recommended default** ⭐ |
| **15** | ~1.8 min | ~22 min | Medium | If 10 works well |
| **20** | ~1.5 min | ~18 min | Medium | Aggressive optimization |
| **30+** | ~1 min | ~12 min | High | Not recommended (rate limits) |

**Recommendation: Start with 10 threads** ⭐

---

## 📝 Configuration Reference

### **Full `config_multithreaded.json` Structure:**

```json
{
  "credentials": {
    "client_id": "your-client-id",
    "client_secret": "your-client-secret"
  },
  "extraction": {
    "year": 2025,
    "start_month": 1,        // 1 = January, 12 = December
    "end_month": 12,         // Extract from start_month to end_month
    "start_index": 0         // Site index to start from (0 = first site)
  },
  "multithreading": {
    "enabled": true,         // Enable/disable multithreading
    "max_workers": 10,       // Number of threads (5-20 recommended)
    "rate_limit_per_second": 10  // Max requests per second
  },
  "api": {
    "base_url": "https://gridlogic-api.sn.tesla.services",
    "token_refresh_interval": 80,    // Refresh token every N sites
    "request_timeout": 60            // API request timeout (seconds)
  },
  "files": {
    "site_list": "Tesla_PV_Production_Sites_Asof_Dec25.xlsx",
    "output_dir": "output",
    "json_dir": "output/json",
    "csv_dir": "output/csv",
    "log_dir": "logs"
  }
}
```

---

## 🚀 Advanced Usage

### **Resume from Specific Month:**

**Scenario:** Script crashed at July

**Solution:**
```json
{
  "extraction": {
    "start_month": 7,
    "end_month": 12,
    "start_index": 0
  }
}
```

**Result:** Extracts July-December only

---

### **Resume from Specific Site:**

**Scenario:** Script crashed at site 450 during July

**Solution:**
```json
{
  "extraction": {
    "start_month": 7,
    "end_month": 7,
    "start_index": 450
  }
}
```

**Note:** This will overwrite the existing July file. Save partial data first if needed.

---

## 📊 Monitoring Progress

### **Check Log File:**

```bash
# Windows
type logs\all_months_multithreaded_*.log

# Or open in text editor
notepad logs\all_months_multithreaded_20260121_1100.log
```

### **Log Shows:**
- Current month being processed
- Number of threads used
- Sites completed (updated every 50 sites)
- Individual site status
- Monthly summaries
- Total time elapsed

---

## ⚠️ Important Notes

### **1. Thread Safety**

The script uses thread-safe mechanisms:
- ✅ `threading.Lock()` for token refresh
- ✅ `threading.Lock()` for counter updates
- ✅ `ThreadPoolExecutor` for thread management

**No manual thread management needed!**

---

### **2. API Rate Limiting**

**If you see 429 errors:**
1. Reduce `max_workers` to 5
2. Increase `rate_limit_per_second` delay
3. Wait a few minutes before retrying

---

### **3. Token Management**

**The script automatically:**
- ✅ Refreshes token every 80 sites
- ✅ Handles 401 errors (retries with new token)
- ✅ Thread-safe token refresh (no race conditions)

**You don't need to do anything!**

---

## 🎉 Success Indicators

### **Script is Working Well If:**

1. ✅ No 429 errors (rate limiting)
2. ✅ Success rate ~41% (same as sequential)
3. ✅ Time per month ~2.5 minutes (10 threads)
4. ✅ All 791 sites processed per month
5. ✅ JSON files created in `output/json/`

---

## 🔄 Comparison with Sequential Script

### **When to Use Sequential:**
- First-time extraction (to establish baseline)
- Very conservative approach needed
- Network is unstable
- Testing/debugging

**Script:** `extract_all_months_2025.py`
**Config:** `config.json`

---

### **When to Use Multithreaded:**
- Need results quickly (30 min vs 4.4 hours)
- Stable network connection
- After testing with sequential version
- Regular monthly extractions

**Script:** `extract_all_months_2025_multithreaded.py` ⭐
**Config:** `config_multithreaded.json`

---

## ✅ Checklist Before Running

- [ ] `config_multithreaded.json` exists
- [ ] `Tesla_PV_Production_Sites_Asof_Dec25.xlsx` exists
- [ ] `start_month` and `end_month` are set correctly (1-12)
- [ ] `max_workers` is set (recommended: 10)
- [ ] Credentials are correct
- [ ] Internet connection is stable
- [ ] You have ~30 minutes available (for full 12-month run)

---

## 🎯 Quick Commands

### **Extract All Months (Default):**
```bash
python extract_all_months_2025_multithreaded.py
```

### **Extract January Only (Test):**
1. Edit `config_multithreaded.json` → set `end_month: 1`
2. Run: `python extract_all_months_2025_multithreaded.py`

### **Convert to CSV:**
```bash
python convert_json_to_csv.py output/json/january_2025_extraction.json
```

### **Check Log:**
```bash
type logs\all_months_multithreaded_*.log
```

---

## 📘 Additional Documentation

- **Multithreading Review:** `multi_thread_review.md` - Technical details
- **Sequential Version:** `README_ALL_MONTHS.md` - Non-threaded version
- **Design Document:** `all_months_extraction.md` - Original design

---

## 🚀 Summary

**Multithreaded extraction is:**
- ✅ **10x faster** (30 min vs 4.4 hours)
- ✅ **Thread-safe** (no race conditions)
- ✅ **Easy to use** (just edit config.json)
- ✅ **Same output** (compatible with CSV conversion)
- ✅ **Configurable** (5-20 threads)

**Start with 10 threads and enjoy the speed!** ⚡

---

**Questions? Check the log file or review `multi_thread_review.md` for technical details.** 📘


