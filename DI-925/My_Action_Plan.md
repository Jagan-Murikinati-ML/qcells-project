# My Action Plan - DI-925

---

## 📋 **PRIORITY ORDER**

### **1. Ask About OEM Site ID (TODAY - 5 minutes)**

**Action:**
- Post comment in JIRA ticket asking Sanjeev/Juan about correct field
- Use: `JIRA_Comment_OEM_Site_ID_Question.md`

**Why First:**
- Blocks IL final delivery
- Quick question, just need their answer
- Can't proceed without knowing the correct field

**Status:** ⏳ Waiting for response

---

### **2. Start TX Data Extraction (THIS WEEK)**

**Action:**
- Create TX_QUERY_v2.kql based on IL_QUERY_v2.kql
- Use Central Time (same as IL)
- Use hour-beginning SOC (same as IL V2)
- **Leave OEM Site ID as `assetId` for now** (will fix once Sanjeev responds)
- Extract TX data for 1,439 sites

**Why Second:**
- Shuai asked for this "next week"
- Don't need to wait for OEM Site ID answer to start
- Can fix OEM Site ID in both IL and TX together once we know the answer

**Timeline:** This week (while waiting for OEM Site ID answer)

**Steps:**
1. ✅ Review TX site list
2. ✅ Create TX_QUERY_v2.kql (copy from IL_QUERY_v2.kql, change site list)
3. ✅ Run query in Fabric Eventhouse
4. ✅ Upload to lakehouse
5. ✅ Process with Python scripts
6. ✅ Deliver to Shuai (with note about OEM Site ID pending correction)

---

### **3. Tag Sanjeev for Negative Values Investigation (AFTER TX EXTRACTION)**

**Action:**
- Post comment in JIRA ticket tagging Sanjeev for help
- Use: `JIRA_Comment_Negative_Values_Tag_Sanjeev.md`

**Why Third:**
- You've done your part (identified the issue, quantified it)
- Root cause investigation requires device/OEM knowledge you don't have
- Sanjeev can investigate or assign to the right team

**Timeline:** After TX extraction is complete

---

### **4. Fix OEM Site ID for Both IL and TX (WHEN SANJEEV RESPONDS)**

**Action:**
- Update IL_QUERY_v2.kql with correct field
- Update TX_QUERY_v2.kql with correct field
- Re-run both queries
- Re-process through lakehouse
- Deliver corrected datasets to Shuai

**Why Fourth:**
- Depends on Sanjeev's response
- Can fix both IL and TX at the same time
- More efficient than fixing IL now and TX later

**Timeline:** When Sanjeev responds (could be today, tomorrow, or next week)

---

## 🚀 **TODAY'S TASKS**

### **Morning:**
1. ✅ Post OEM Site ID question in JIRA (5 min)
2. ✅ Start creating TX_QUERY_v2.kql (30 min)

### **Afternoon:**
3. ✅ Review TX site list and account mapping (30 min)
4. ✅ Run TX query in Fabric Eventhouse (1 hour)
5. ✅ Upload TX results to lakehouse (15 min)

---

## 📅 **THIS WEEK'S TIMELINE**

### **Monday (Today):**
- ✅ Ask about OEM Site ID
- ✅ Start TX extraction

### **Tuesday:**
- ✅ Complete TX extraction
- ✅ Process TX data through lakehouse
- ✅ Create TX account mapping

### **Wednesday:**
- ✅ Export TX final results
- ✅ Deliver TX dataset to Shuai (with note about OEM Site ID)

### **Thursday:**
- ✅ Tag Sanjeev for negative values investigation
- ⏳ Wait for OEM Site ID response

### **Friday:**
- ✅ Fix OEM Site ID (if Sanjeev responded)
- ✅ Re-deliver corrected IL and TX datasets

---

## 💬 **COMMUNICATION PLAN**

### **JIRA Comment 1 (Post Today):**
Use `JIRA_Comment_OEM_Site_ID_Question.md`
- Tag: @Sanjeev Lakkaraju @Juan Camilo Gonzalez Angarita
- Ask: Which field is OEM Site ID?

### **JIRA Comment 2 (Post After TX Extraction):**
Use `JIRA_Comment_Negative_Values_Tag_Sanjeev.md`
- Tag: @Sanjeev Lakkaraju @Shuai Zhang
- Request: Help investigating negative values root cause

### **Email to Shuai (After TX Delivery):**
> "Hi Shuai,
> 
> I've completed the TX data extraction following the same format as IL (Central Time, hour-beginning SOC, two-level aggregation).
> 
> **Note:** I've identified that the OEM Site ID column may need correction (currently showing AR Site ID). I've asked Sanjeev and Juan to confirm the correct field, and will re-deliver both IL and TX datasets once confirmed.
> 
> I've also tagged Sanjeev to help investigate the negative energy values root cause, as this requires device/OEM integration knowledge.
> 
> Attachments:
> - TX_battery_discharge_data_v2.csv
> - TX_QUERY_v2.kql
> 
> Best,
> Jagan"

---

## ✅ **WHAT YOU KNOW vs. DON'T KNOW**

### **✅ What You Know (Your Responsibility):**
- ✅ How to extract data from silverCommDataSite
- ✅ How to aggregate (sum → average)
- ✅ How to convert timezones
- ✅ How to calculate hour-beginning SOC
- ✅ How to identify negative values in raw data
- ✅ How to quantify the issue (0.15% of records)

### **❌ What You Don't Know (Need Help):**
- ❌ Which field is OEM Site ID → **Ask Sanjeev/Juan**
- ❌ Why negative values exist → **Ask Sanjeev to investigate**
- ❌ Device configurations → **Not your responsibility**
- ❌ OEM API integration details → **Not your responsibility**

**This is PERFECTLY FINE!** You're a data analyst, not a device engineer. Tag the right people for help.

---

## 🎯 **SUCCESS CRITERIA**

### **By End of This Week:**
- ✅ OEM Site ID question posted
- ✅ TX data extracted and delivered
- ✅ Negative values investigation tagged to Sanjeev
- ⏳ Waiting for Sanjeev's responses

### **By End of Next Week:**
- ✅ OEM Site ID corrected in both IL and TX
- ✅ Final corrected datasets delivered to Shuai
- ✅ Negative values root cause identified (by Sanjeev's team)

---

## 📝 **FILES TO USE**

1. **`JIRA_Comment_OEM_Site_ID_Question.md`** - Post today
2. **`JIRA_Comment_Negative_Values_Tag_Sanjeev.md`** - Post after TX extraction
3. **`IL_QUERY_v2.kql`** - Template for TX query
4. **`Work_Items_Summary.md`** - Full details of all tasks

---

## 🚀 **START NOW:**

**Copy `JIRA_Comment_OEM_Site_ID_Question.md` and post it in the JIRA ticket!**

Then start working on TX extraction while you wait for the answer.

---

**You're doing great! This is the right approach - ask for help when you need it, and keep moving forward on what you can do.** 💪

