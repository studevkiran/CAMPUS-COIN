# 🚀 Quick WhatsApp Testing Guide - CampusCoin

Test WhatsApp notifications using SNEHA-SAURABHA credentials before setting up your own.

---

## ✅ Setup Complete!

Your testing environment is ready with:
- ✅ Infobip API credentials from SNEHA-SAURABHA
- ✅ Template: `registration_confirmation_v4` (approved)
- ✅ Test number: **9353469919**
- ✅ Test script: `test_whatsapp.py`

---

## 🧪 Quick Test (2 Minutes)

### Step 1: Install Required Package

```bash
pip install python-dotenv requests
```

### Step 2: Run Test Script

```bash
python3 test_whatsapp.py
```

This will send **4 test messages** to **9353469919**:
1. Account Approval confirmation
2. Payment confirmation
3. Merchant payment receipt
4. Lecturer reward notification

### Step 3: Check WhatsApp

Check your WhatsApp (9353469919) for 4 messages from **+91 9980557785**

---

## 📱 Manual Testing

### Test Individual Notifications

```python
# In Python shell
from whatsapp_service import whatsapp_service
from dotenv import load_dotenv

# Load test credentials
load_dotenv('.env.whatsapp.test')

# Test approval notification
whatsapp_service.send_approval_confirmation({
    'name': 'Kiran Test',
    'username': 'kiran',
    'mobile': '9353469919',
    'role': 'student'
})
```

---

## 🔧 Production Setup (Later)

### Step 1: Create Your Own Infobip Account

1. Sign up: https://www.infobip.com/
2. Get 100 free trial messages
3. Note your API Key and WhatsApp number

### Step 2: Create CampusCoin-Specific Template

**Template Name:** `campuscoin_approval` (or similar)

**Template Body:**
```
✅ ACCOUNT APPROVED

Hi {{1}}, 👋
Your CampusCoin account has been approved!

Username: {{2}}
Role: {{3}}

Login: {{4}}

Welcome to CampusCoin MET! 🪙
```

**Variables:** 4
- {{1}} = Name
- {{2}} = Username
- {{3}} = Role
- {{4}} = Login URL

### Step 3: Wait for Template Approval

- Time: 24-48 hours
- Check: Infobip portal → Templates section
- Status: Pending → Approved ✓

### Step 4: Update Configuration

In Vercel environment variables:

```bash
WHATSAPP_PROVIDER=infobip
INFOBIP_API_KEY=your_new_api_key_here
INFOBIP_BASE_URL=api.infobip.com
INFOBIP_WHATSAPP_NUMBER=your_number
INFOBIP_TEMPLATE_NAME=campuscoin_approval  # Your new template
BASE_URL=https://campus-coin-kohl.vercel.app
```

### Step 5: Update WhatsApp Service

The code is already flexible - just change the template name!

**That's it!** No code changes needed, just update the template name in environment variables.

---

## 📊 Current Template Mismatch

### Issue

SNEHA-SAURABHA template has **8 variables**:
1. Name
2. Mobile
3. Email
4. Registration Category
5. Food Preference
6. T-Shirt Size
7. Amount
8. Confirmation Link

CampusCoin notifications need **4-6 variables**:
1. Name
2. Username/Amount
3. Role/Reason
4. Login URL/Balance

### Solution

**Option A: Test Now (Recommended)**
- Use current template with adapted data
- Some fields will show placeholder values
- Focus: Verify message delivery works

**Option B: Wait for Your Template**
- Create CampusCoin-specific template first
- Perfect variable matching
- Clean messages from day 1

---

## ⚠️ Important Notes for Testing

### Do's ✅
- ✅ Test with your own number (9353469919)
- ✅ Limit tests to 10-20 messages max
- ✅ Wait 2 seconds between messages
- ✅ Check Infobip portal logs
- ✅ Document any issues

### Don'ts ❌
- ❌ Don't test with random numbers
- ❌ Don't send bulk messages (uses SNEHA quota)
- ❌ Don't commit .env.whatsapp.test to git
- ❌ Don't use for production (temporary credentials)
- ❌ Don't exceed 20 test messages

### Security
- 🔐 Credentials are in `.env.whatsapp.test` (gitignored)
- 🔐 Never commit API keys to repository
- 🔐 After testing, delete or secure the file
- 🔐 Production: Use Vercel environment variables

---

## 🐛 Troubleshooting

### "WhatsApp not configured"
```bash
# Check if .env file exists
ls -la .env.whatsapp.test

# Check if dotenv is installed
pip install python-dotenv

# Run with explicit env file
python3 -c "from dotenv import load_dotenv; load_dotenv('.env.whatsapp.test'); print('Loaded')"
```

### "Template not found"
- Template name mismatch
- Check exact name: `registration_confirmation_v4`
- Verify in Infobip portal

### "Message not received"
- Check phone number format: 9353469919 (10 digits)
- Verify WhatsApp is installed on that number
- Check Infobip portal → Messages → Logs
- Allow 30-60 seconds for delivery

### "Rate limit exceeded"
- Built-in 2-second delay should prevent this
- If testing manually, add delays
- Max 30 messages/minute

---

## 📈 Next Steps

### Immediate (Testing Phase)
1. ✅ Run `python3 test_whatsapp.py`
2. ✅ Verify 4 messages received
3. ✅ Check message formatting
4. ✅ Test with your mobile

### Short Term (This Week)
1. Sign up for Infobip account
2. Create 4 CampusCoin templates (approval, payment, merchant, reward)
3. Wait for approval (24-48h)
4. Update template names

### Production (When Ready)
1. Add Infobip env vars to Vercel
2. Redeploy CampusCoin
3. Test full registration flow
4. Monitor via Infobip portal
5. Set monthly spending limit

---

## 📞 Support

**SNEHA-SAURABHA Portal Access:**
- Portal: https://portal.infobip.com/
- Username: (SNEHA-SAURABHA account - check with them)
- View: Messages → Logs (to verify delivery)

**Infobip Support:**
- Email: support@infobip.com
- Docs: https://www.infobip.com/docs/whatsapp

**CampusCoin:**
- Email: studev.kiran@gmail.com
- Mobile: +91 9353 469919

---

## 🎯 Summary

### Test Now
```bash
python3 test_whatsapp.py
```
Check WhatsApp on **9353469919** for 4 messages.

### Customize Later
1. Create your Infobip account
2. Design CampusCoin templates
3. Update `INFOBIP_TEMPLATE_NAME`
4. Done! (No code changes)

---

**Status:** ✅ Ready to test  
**Test Number:** 9353469919  
**Messages to Expect:** 4  
**Time:** ~30 seconds  

Happy testing! 🚀
