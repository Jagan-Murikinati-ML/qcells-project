# 🔄 Multithreading Review - Tesla API Extraction

**Date:** 2026-01-21  
**Purpose:** Analyze if multithreading can speed up extraction  
**Current Time:** ~25 minutes per month (791 sites)

---

## 📊 Current Performance Analysis

### **API Calls Breakdown:**

#### **Per Month Extraction:**

| Operation | Count | Time per Call | Total Time |
|-----------|-------|---------------|------------|
| **Token refresh** | ~10 times | ~1 second | ~10 seconds |
| **Site data API calls** | 791 sites | ~1.5 seconds | ~1,187 seconds |
| **Rate limiting delays** | 79 delays | 1 second each | ~79 seconds |
| **Processing overhead** | - | - | ~50 seconds |
| **TOTAL** | - | - | **~1,326 seconds (~22 minutes)** |

#### **For All 12 Months:**

| Metric | Value |
|--------|-------|
| **Total API calls** | 791 sites × 12 months = **9,492 calls** |
| **Token refreshes** | ~120 times (every 80 sites) |
| **Total time (sequential)** | ~22 min × 12 = **~264 minutes (~4.4 hours)** |

---

## 🚀 Multithreading Potential

### **Question: Can we use multithreading?**

**Answer: YES! ✅ But with careful considerations.**

---

## ⚡ Speed Improvement Estimate

### **Current (Sequential):**
```
Site 1 → Wait 1.5s → Site 2 → Wait 1.5s → Site 3 → ...
Total: 791 × 1.5s = ~1,187 seconds (~20 minutes)
```

### **With Multithreading (10 threads):**
```
Thread 1: Site 1, 11, 21, 31, ... (79 sites)
Thread 2: Site 2, 12, 22, 32, ... (79 sites)
Thread 3: Site 3, 13, 23, 33, ... (79 sites)
...
Thread 10: Site 10, 20, 30, ... (79 sites)

All threads run in parallel!
Total: 79 × 1.5s = ~119 seconds (~2 minutes)
```

**Speed improvement: 20 minutes → 2 minutes = 10x faster!** 🚀

---

## 📈 Performance Comparison

| Approach | Time per Month | Time for 12 Months | Speed Gain |
|----------|----------------|-------------------|------------|
| **Sequential (current)** | ~22 minutes | ~4.4 hours | 1x (baseline) |
| **5 threads** | ~5 minutes | ~1 hour | **4-5x faster** |
| **10 threads** | ~2.5 minutes | ~30 minutes | **8-10x faster** |
| **20 threads** | ~1.5 minutes | ~18 minutes | **12-15x faster** |
| **50 threads** | ~1 minute | ~12 minutes | **15-20x faster** |

---

## ✅ Advantages of Multithreading

### **1. Massive Speed Improvement**
- ✅ 10 threads = **10x faster** (22 min → 2 min per month)
- ✅ 12 months: **4.4 hours → 30 minutes**

### **2. Better Resource Utilization**
- ✅ CPU is idle while waiting for API responses
- ✅ Multithreading uses that idle time productively

### **3. Same API Call Count**
- ✅ Still 791 calls per month (no extra load on Tesla API)
- ✅ Just making calls in parallel instead of sequential

### **4. Scalable**
- ✅ Easy to adjust thread count (5, 10, 20, 50)
- ✅ Can tune based on API rate limits

---

## ⚠️ Challenges & Risks

### **1. API Rate Limiting** ⚠️ **CRITICAL**

**Problem:**
- Tesla API might have rate limits (e.g., max 10 requests/second)
- Too many parallel requests could trigger:
  - 429 (Too Many Requests) errors
  - Temporary IP ban
  - Account suspension

**Solution:**
- Start with **5-10 threads** (conservative)
- Add rate limiting (e.g., max 5 requests/second)
- Monitor for 429 errors
- Implement exponential backoff

---

### **2. Token Management** ⚠️

**Problem:**
- Current: Token refreshes every 80 sites (sequential)
- Multithreading: Multiple threads share same token
- Race condition: Thread 1 refreshes token while Thread 2 is using it

**Solution:**
- Use **thread-safe token management** (locks)
- Refresh token proactively before expiration
- All threads share the same token (no duplicate refreshes)

---

### **3. Memory Usage**

**Problem:**
- 10 threads = 10 concurrent API requests
- Each request holds response data in memory

**Solution:**
- Not a real issue (791 sites × 10 threads = manageable)
- Each response is ~2-3 KB (very small)

---

### **4. Error Handling**

**Problem:**
- One thread fails → doesn't affect other threads
- Need to track which sites failed

**Solution:**
- Collect results from all threads
- Retry failed sites at the end
- Log errors per thread

---

## 🔧 Implementation Approaches

### **Option 1: ThreadPoolExecutor (Simple)** ⭐ **RECOMMENDED**

**Pros:**
- ✅ Built-in Python library (`concurrent.futures`)
- ✅ Easy to implement (~20 lines of code)
- ✅ Automatic thread management
- ✅ Clean error handling

**Cons:**
- ❌ GIL (Global Interpreter Lock) - but not an issue for I/O-bound tasks

**Code snippet:**
```python
from concurrent.futures import ThreadPoolExecutor, as_completed

def extract_month_data_multithreaded(year, month, site_ids, max_workers=10):
    results = []
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        future_to_site = {
            executor.submit(extract_site_data, site_id, year, month, ...): site_id
            for site_id in site_ids
        }
        
        # Collect results as they complete
        for future in as_completed(future_to_site):
            site_id = future_to_site[future]
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                logging.error(f"Failed for {site_id}: {e}")
    
    return results
```

---

### **Option 2: asyncio (Advanced)**

**Pros:**
- ✅ More efficient for I/O-bound tasks
- ✅ Can handle 100s of concurrent requests
- ✅ Lower overhead than threads

**Cons:**
- ❌ Requires rewriting code with `async/await`
- ❌ More complex
- ❌ Requires `aiohttp` instead of `requests`

---

### **Option 3: Multiprocessing**

**Pros:**
- ✅ Bypasses GIL
- ✅ True parallelism

**Cons:**
- ❌ Overkill for I/O-bound tasks
- ❌ Higher memory usage
- ❌ More complex (process communication)

---

## 🎯 Recommended Approach

### **Use ThreadPoolExecutor with 10 threads** ⭐

**Why:**
1. ✅ Simple to implement
2. ✅ 10x speed improvement
3. ✅ Low risk (conservative thread count)
4. ✅ Easy to tune (change `max_workers`)

---

## 📋 Implementation Plan

### **Changes Needed:**

1. **Add thread-safe token management**
   - Use `threading.Lock()` for token refresh
   - Prevent race conditions

2. **Modify `extract_month_data()` function**
   - Use `ThreadPoolExecutor`
   - Submit all sites to thread pool
   - Collect results as they complete

3. **Add rate limiting**
   - Limit to 5-10 requests/second
   - Use `threading.Semaphore` or `time.sleep()`

4. **Add retry logic**
   - Retry failed sites (429 errors, timeouts)
   - Exponential backoff

5. **Update configuration**
   - Add `max_workers` to `config.json`
   - Add `rate_limit_per_second`

---

## 🔍 Risk Assessment

| Risk | Severity | Likelihood | Mitigation |
|------|----------|------------|------------|
| **API rate limiting (429)** | High | Medium | Start with 5 threads, monitor errors |
| **Token race condition** | Medium | High | Use thread locks |
| **Account suspension** | High | Low | Conservative thread count (5-10) |
| **Memory issues** | Low | Low | Not a concern for 791 sites |
| **Code complexity** | Low | Low | ThreadPoolExecutor is simple |

---

## 💡 Proof of Concept Code

### **Thread-Safe Token Management:**

```python
import threading

# Global lock for token refresh
token_lock = threading.Lock()

def ensure_valid_token_threadsafe():
    """
    Thread-safe token refresh
    """
    global SITES_PROCESSED_SINCE_TOKEN, ACCESS_TOKEN

    with token_lock:  # Only one thread can refresh at a time
        if ACCESS_TOKEN is None or SITES_PROCESSED_SINCE_TOKEN >= TOKEN_REFRESH_INTERVAL:
            logging.info(f"Token refresh needed (processed {SITES_PROCESSED_SINCE_TOKEN} sites)")
            return get_new_access_token()

        return ACCESS_TOKEN
```

---

### **Multithreaded Extraction:**

```python
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# Thread-safe counter
sites_processed_lock = threading.Lock()

def extract_site_data_threadsafe(site_id, year, month, month_name, start_date, end_date):
    """
    Thread-safe version of extract_site_data
    """
    global SITES_PROCESSED_SINCE_TOKEN

    # Get token (thread-safe)
    token = ensure_valid_token_threadsafe()
    if not token:
        return {
            'site_id': site_id,
            'status': 'auth_failed',
            'message': 'Failed to get access token'
        }

    # Make API call
    params = {
        'target_id': site_id,
        'signals': 'solar_energy_exported',
        'start_datetime': start_date,
        'end_datetime': end_date
    }

    headers = {'Authorization': f'Bearer {token}'}

    try:
        response = requests.get(HISTORY_ENDPOINT, headers=headers, params=params, timeout=60)

        # Increment counter (thread-safe)
        with sites_processed_lock:
            SITES_PROCESSED_SINCE_TOKEN += 1

        # ... rest of the logic (same as before)

    except Exception as e:
        with sites_processed_lock:
            SITES_PROCESSED_SINCE_TOKEN += 1

        return {
            'site_id': site_id,
            'status': 'error',
            'message': str(e)
        }


def extract_month_data_multithreaded(year, month, site_ids, max_workers=10):
    """
    Extract data using multithreading
    """
    start_date, end_date, month_name = get_month_dates(year, month)

    logging.info(f"\n{'='*70}")
    logging.info(f"EXTRACTING {month_name.upper()} {year} (MULTITHREADED)")
    logging.info(f"{'='*70}")
    logging.info(f"Threads: {max_workers}")
    logging.info(f"Sites to process: {len(site_ids)}")

    results = []
    month_start_time = datetime.now()

    # Create thread pool
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        future_to_site = {
            executor.submit(
                extract_site_data_threadsafe,
                site_id, year, month, month_name, start_date, end_date
            ): site_id
            for site_id in site_ids
        }

        # Collect results as they complete
        completed = 0
        for future in as_completed(future_to_site):
            site_id = future_to_site[future]
            completed += 1

            try:
                result = future.result()
                results.append(result)

                # Log progress
                if completed % 50 == 0:
                    logging.info(f"  Progress: {completed}/{len(site_ids)} sites completed")

                # Log status
                if result['status'] == 'success':
                    logging.info(f"[{completed}/{len(site_ids)}] {site_id}: {result.get('monthly_production_kwh', 0)} kWh")
                elif result['status'] in ['no_content', 'no_production']:
                    logging.warning(f"[{completed}/{len(site_ids)}] {site_id}: {result['status']}")
                else:
                    logging.error(f"[{completed}/{len(site_ids)}] {site_id}: {result['status']}")

            except Exception as e:
                logging.error(f"Failed to get result for {site_id}: {e}")
                results.append({
                    'site_id': site_id,
                    'status': 'error',
                    'message': f'Thread execution failed: {str(e)}'
                })

    # Save results
    output_file = os.path.join(JSON_DIR, f'{month_name}_{year}_extraction.json')
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)

    month_duration = (datetime.now() - month_start_time).total_seconds()

    logging.info(f"\nSaved: {output_file}")
    logging.info(f"{month_name.capitalize()} completed in {month_duration/60:.1f} minutes")

    return results
```

---

## 📊 Expected Performance

### **Current (Sequential):**

```
Month 1: 22 minutes
Month 2: 22 minutes
...
Month 12: 22 minutes
Total: 264 minutes (4.4 hours)
```

### **With 10 Threads:**

```
Month 1: 2.5 minutes
Month 2: 2.5 minutes
...
Month 12: 2.5 minutes
Total: 30 minutes (0.5 hours)
```

**Time saved: 4.4 hours → 0.5 hours = 88% reduction!** 🚀

---

## 🎯 Recommendation

### **Should we implement multithreading?**

**YES! ✅ Highly Recommended**

**Reasons:**

1. ✅ **Massive time savings:** 4.4 hours → 30 minutes
2. ✅ **Simple implementation:** ~50 lines of code changes
3. ✅ **Low risk:** Start with 5-10 threads (conservative)
4. ✅ **Easy to tune:** Adjust `max_workers` in config
5. ✅ **No extra API calls:** Same 9,492 calls, just parallel

---

## 🚦 Implementation Strategy

### **Phase 1: Conservative (5 threads)** ⭐ **START HERE**

**Config:**
```json
{
  "multithreading": {
    "enabled": true,
    "max_workers": 5,
    "rate_limit_per_second": 5
  }
}
```

**Expected:**
- Time per month: ~5 minutes (instead of 22)
- Total time: ~1 hour (instead of 4.4 hours)
- Risk: Very low

**Test:**
- Run for 1 month (January)
- Monitor for 429 errors
- Check if all sites processed correctly

---

### **Phase 2: Moderate (10 threads)**

**If Phase 1 succeeds:**
```json
{
  "multithreading": {
    "max_workers": 10
  }
}
```

**Expected:**
- Time per month: ~2.5 minutes
- Total time: ~30 minutes
- Risk: Low

---

### **Phase 3: Aggressive (20+ threads)**

**If Phase 2 succeeds:**
```json
{
  "multithreading": {
    "max_workers": 20
  }
}
```

**Expected:**
- Time per month: ~1.5 minutes
- Total time: ~18 minutes
- Risk: Medium (watch for rate limits)

---

## ⚠️ What to Monitor

### **During Execution:**

1. **429 Errors (Rate Limiting)**
   - If you see these → reduce thread count
   - Add delays between requests

2. **401 Errors (Auth Failures)**
   - Check token refresh logic
   - Ensure thread-safe token management

3. **Timeout Errors**
   - Increase timeout from 60s to 120s
   - Some sites might be slow

4. **Success Rate**
   - Should be same as sequential (~41% success)
   - If lower → investigate

---

## 📋 Code Changes Summary

### **Files to Modify:**

1. **`config.json`** - Add multithreading settings
2. **`extract_all_months_2025.py`** - Add threading logic

### **Changes:**

1. ✅ Add `threading.Lock()` for token management
2. ✅ Add `ThreadPoolExecutor` for parallel execution
3. ✅ Make `extract_site_data()` thread-safe
4. ✅ Update `extract_month_data()` to use threads
5. ✅ Add progress tracking for parallel execution

**Total changes:** ~100 lines of code

---

## 🎯 Final Verdict

| Aspect | Rating | Notes |
|--------|--------|-------|
| **Speed Improvement** | ⭐⭐⭐⭐⭐ | 10x faster (4.4h → 30min) |
| **Implementation Difficulty** | ⭐⭐⭐☆☆ | Moderate (ThreadPoolExecutor is simple) |
| **Risk Level** | ⭐⭐☆☆☆ | Low (start with 5 threads) |
| **Code Complexity** | ⭐⭐☆☆☆ | Low (minimal changes) |
| **Maintenance** | ⭐⭐⭐⭐☆ | Easy (well-documented pattern) |

**Overall: HIGHLY RECOMMENDED ✅**

---

## 🚀 Next Steps

### **Option A: Implement Now** ⭐ **RECOMMENDED**

1. Create `extract_all_months_2025_multithreaded.py`
2. Add threading logic
3. Test with 5 threads on January
4. If successful, run all 12 months
5. Compare results with sequential version

---

### **Option B: Test First**

1. Run sequential version for January (baseline)
2. Implement multithreaded version
3. Run multithreaded for January
4. Compare results (should be identical)
5. If identical, proceed with all months

---

### **Option C: Skip for Now**

- Use sequential version (works fine)
- Implement multithreading later if needed
- 4.4 hours is acceptable for one-time extraction

---

## 💬 Discussion Points

### **Questions to Consider:**

1. **Is 4.4 hours acceptable?**
   - If yes → stick with sequential
   - If no → implement multithreading

2. **Will we run this frequently?**
   - One-time → sequential is fine
   - Monthly → multithreading worth it

3. **Risk tolerance?**
   - Conservative → start with 5 threads
   - Aggressive → start with 10-20 threads

4. **Development time?**
   - Have 2-3 hours to implement? → Do it
   - Need results today? → Use sequential

---

**My recommendation: Implement multithreading with 5-10 threads. The time savings (4.4h → 30min) are worth the ~2 hours of development time.** 🎯


