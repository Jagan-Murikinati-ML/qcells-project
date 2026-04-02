# Decision Required: How to Handle Sites with Multiple OEMs

**Date:** 2026-03-09  
**Ticket:** DI-925  
**From:** Juan Camilo Gonzalez Angarita

---

## 🎯 **THE ISSUE:**

Some sites have **multiple OEMs** registered in the system:

### **Examples from Juan's Query:**

| Site ID | OEM 0 | OEM 0 Site ID | OEM 1 | OEM 1 Site ID |
|---------|-------|---------------|-------|---------------|
| 100003792 | Qcells | 100003792 | Qcells | SMUYKDMZEN |
| 100004074 | Qcells | 100004074 | Tesla | 7c7ae118-9d0e-426a-9bfe-b125528ba689 |
| 400060124 | Enphase | 6095718 | Tesla | 962ae436-b29c-4c26-9302-b46c00a2e557 |

**Why this happens:**
- Site has solar from one vendor (e.g., Enphase) + battery from another (e.g., Tesla)
- Both vendors register the site in their systems with different IDs

---

## 📋 **JUAN'S QUESTION:**

> "Unless you have a particular way you'd like to see this data or if you know that 'it's always the 0 OEM' or 'always the max number OEM', Jagan will work on a way to display all of the OEMs for a single site as a single value"

---

## 🤔 **YOUR OPTIONS:**

### **Option A: Use Primary OEM Only (oemInfo.0)** ✅ SIMPLEST

**Query:** `IL_AR_SiteID_Mapping_Simple.kql`

**Logic:**
- Always use `oemInfo.0.oemSiteId`
- Ignore secondary OEMs

**Result:**
| OEM_Site_ID | AR_Site_ID | Battery_OEM |
|-------------|------------|-------------|
| 100004074 | 100004074 | Tesla |
| 400060124 | 6095718 | Enphase |

**Pros:**
- ✅ Simple, clean
- ✅ One value per site
- ✅ Easy to implement

**Cons:**
- ❌ May not match Battery_OEM column
- ❌ Example: Site 100004074 has Battery_OEM=Tesla, but AR_Site_ID would be Qcells ID

---

### **Option B: Match Battery OEM** 🔋 MOST RELEVANT

**Query:** `IL_AR_SiteID_Mapping_v3.kql`

**Logic:**
- Look at the `Battery_OEM` column
- Find the matching OEM in oemInfo entries
- Use that OEM's site ID
- Fallback to oemInfo.0 if no match

**Result:**
| OEM_Site_ID | AR_Site_ID | Battery_OEM |
|-------------|------------|-------------|
| 100004074 | 7c7ae118-9d0e-426a-9bfe-b125528ba689 | Tesla |
| 400060124 | 962ae436-b29c-4c26-9302-b46c00a2e557 | Tesla |

**Pros:**
- ✅ AR_Site_ID matches Battery_OEM
- ✅ Most relevant for battery analysis
- ✅ Logical consistency

**Cons:**
- ❌ More complex query
- ❌ Requires join with silverCommDataSite

---

### **Option C: Concatenate All OEMs** 📝 COMPLETE INFO

**Logic:**
- Combine all OEM site IDs into one string
- Format: "0:Enphase:6095718 + 1:Tesla:962ae..."

**Result:**
| OEM_Site_ID | AR_Site_ID |
|-------------|------------|
| 400060124 | 0:Enphase:6095718 + 1:Tesla:962ae436-b29c-4c26-9302-b46c00a2e557 |

**Pros:**
- ✅ Complete information
- ✅ No data loss

**Cons:**
- ❌ Very long values
- ❌ Hard to read
- ❌ Not standard format

---

### **Option D: Ask Shuai** 💬 SAFEST

**Post in JIRA:**

```
Hi Shuai,

Following up on Juan's comment about sites with multiple OEMs:

Some sites have multiple OEM registrations (e.g., Enphase solar + Tesla battery).

For the AR_Site_ID column, which approach would you prefer:

1. **Use primary OEM only** (oemInfo.0) - Simple, but may not match Battery_OEM
2. **Match battery OEM** - Use the site ID from the vendor that matches Battery_OEM column
3. **Concatenate all** - Show all OEM site IDs (e.g., "0:Enphase:6095718 + 1:Tesla:962ae...")

Example:
- Site 400060124 has Enphase solar (ID: 6095718) + Tesla battery (ID: 962ae...)
- Battery_OEM column shows "Tesla"

Which AR_Site_ID should I use: Enphase's 6095718, or Tesla's 962ae...?

Please let me know your preference.

Thanks,
Jagan
```

---

## 🎯 **MY RECOMMENDATION:**

### **Use Option B: Match Battery OEM** ✅

**Reasoning:**
1. ✅ **Logical consistency** - AR_Site_ID matches Battery_OEM column
2. ✅ **Most relevant** - You're analyzing battery discharge, so use battery vendor's ID
3. ✅ **Clean output** - One value per site
4. ✅ **Shuai will understand** - Makes sense for battery-focused analysis

**Implementation:**
- Use `IL_AR_SiteID_Mapping_v3.kql`
- Same logic for TX sites

---

## 📊 **COMPARISON:**

### **Site 400060124 (Enphase + Tesla):**

| Approach | AR_Site_ID | Battery_OEM | Match? |
|----------|------------|-------------|--------|
| **Option A (Primary)** | 6095718 | Tesla | ❌ No |
| **Option B (Match Battery)** | 962ae436-b29c-4c26-9302-b46c00a2e557 | Tesla | ✅ Yes |
| **Option C (Concatenate)** | 0:Enphase:6095718 + 1:Tesla:962ae... | Tesla | ⚠️ Both |

---

## ✅ **DECISION:**

**Which option do you want to use?**

1. **Option A** - Use `IL_AR_SiteID_Mapping_Simple.kql` (simplest)
2. **Option B** - Use `IL_AR_SiteID_Mapping_v3.kql` (recommended)
3. **Option D** - Ask Shuai first

**Let me know and I'll proceed accordingly!** 🎯

---

## 📝 **NEXT STEPS AFTER DECISION:**

1. ✅ Run the chosen mapping query for IL sites
2. ✅ Run the same logic for TX sites
3. ✅ Update Python export scripts to join with mapping
4. ✅ Apply negative value cleaning (0-7500 range)
5. ✅ Re-deliver both IL and TX datasets

---

**Ready to proceed once you decide!** 🚀

