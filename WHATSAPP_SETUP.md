# 📱 WhatsApp Notification System - CampusCoin Setup Guide

Complete guide for implementing WhatsApp confirmations in CampusCoin MET platform.

---

## 🎯 What This Adds to CampusCoin

WhatsApp notifications enhance the user experience by sending real-time confirmations:

### Current Integrations ✅

1. **Account Approval** - When Blockchain Centre approves new user
2. **Coin Purchase** - When student buys MET tokens via Razorpay
3. **Merchant Payment** - When merchant receives payment from student
4. **Lecturer Reward** - When bank approves lecturer's reward request

### Benefits

- ✅ Instant notifications without app refresh
- ✅ Better user engagement
- ✅ Professional experience
- ✅ Reduces support queries ("Was my account approved?")
- ✅ Non-blocking (CampusCoin works fine even if WhatsApp fails)

---

## 📊 Provider Comparison

| Feature | **Infobip** | **Gupshup** |
|---------|-------------|-------------|
| **Coverage** | Global | India focused |
| **Cost** | ~$0.05/msg (trial: 100 free) | ₹0.25-0.35/msg |
| **Approval Time** | 24-48 hours | 2-4 hours |
| **Support** | Email/Chat | Excellent India support |
| **Best For** | Testing/International | **Production in India** |

**Recommendation**: Start with **Infobip** for testing (100 free messages), switch to **Gupshup** for production.

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Choose Provider

**For Testing**: Infobip (100 free messages)
- Sign up: https://www.infobip.com/

**For Production**: Gupshup (cheaper for India)
- Sign up: https://www.gupshup.io/

### Step 2: Get Credentials

#### Infobip:
1. Login → Settings → API Keys → Create New
2. Copy API Key
3. Go to Channels → WhatsApp → Note your WhatsApp number
4. Base URL: `api.infobip.com` (usually default)

#### Gupshup:
1. Login → Settings → API Keys
2. Copy API Key
3. Note your App Name
4. Template ID will be generated after template approval

### Step 3: Add to Vercel

Go to Vercel Dashboard → Your Project → Settings → Environment Variables

**For Infobip:**
```bash
WHATSAPP_PROVIDER=infobip
INFOBIP_API_KEY=your_api_key_here
INFOBIP_BASE_URL=api.infobip.com
INFOBIP_WHATSAPP_NUMBER=919980557785
INFOBIP_TEMPLATE_NAME=campuscoin_notification
BASE_URL=https://campus-coin-kohl.vercel.app
```

**For Gupshup:**
```bash
WHATSAPP_PROVIDER=gupshup
GUPSHUP_API_KEY=your_gupshup_api_key
GUPSHUP_APP_NAME=your_app_name
GUPSHUP_TEMPLATE_ID=campuscoin_notification
BASE_URL=https://campus-coin-kohl.vercel.app
```

### Step 4: Create Templates (See Templates Section Below)

### Step 5: Redeploy on Vercel

Click "Redeploy" in your Vercel dashboard to apply environment variables.

### Step 6: Test

After template approval, test with your mobile:
1. Register a new account
2. Login as Blockchain Centre
3. Approve the account
4. Check WhatsApp for confirmation message

---

## 📝 WhatsApp Template Creation

You need to create templates in your provider portal and get Meta/WhatsApp approval.

### Template 1: Account Approval

**Template Name:** `campuscoin_approval`  
**Category:** UTILITY  
**Language:** English

**Header:** Text
```
✅ ACCOUNT APPROVED
```

**Body:**
```
Hi {{1}}, 👋

Your CampusCoin account has been approved by the Blockchain Centre!

📋 *Account Details:*
👤 Name: {{1}}
🆔 Username: {{2}}
👔 Role: {{3}}

🔗 Login now: {{4}}

Welcome to CampusCoin MET! 🪙
```

**Footer:** (optional)
```
Contact: studev.kiran@gmail.com
```

**Buttons:** (optional)
- Button 1: URL → "Login" → `{{1}}`

**Variables:** 4
- {{1}} = User name
- {{2}} = Username
- {{3}} = Role
- {{4}} = Login URL

---

### Template 2: Payment Confirmation

**Template Name:** `campuscoin_payment`  
**Category:** UTILITY  
**Language:** English

**Header:** Text
```
💰 PAYMENT RECEIVED
```

**Body:**
```
Hi {{1}}, 👋

You have received MET tokens!

📋 *Transaction Details:*
💵 Amount: {{2}} MET
👤 From: {{3}}
🆔 Transaction ID: {{4}}
💼 New Balance: {{5}} MET

🔗 View dashboard: {{6}}

Thank you for using CampusCoin MET! 🪙
```

**Footer:**
```
Questions? Contact Blockchain Centre
```

**Buttons:**
- Button 1: URL → "View Dashboard" → `{{6}}`

**Variables:** 6
- {{1}} = Name
- {{2}} = Amount
- {{3}} = From user
- {{4}} = Transaction ID
- {{5}} = New balance
- {{6}} = Dashboard URL

---

### Template 3: Merchant Payment

**Template Name:** `campuscoin_merchant`  
**Category:** UTILITY  
**Language:** English

**Header:** Text
```
🛒 PAYMENT RECEIVED
```

**Body:**
```
Hi {{1}}, 👋

You have received a payment in MET tokens!

📋 *Transaction Details:*
💵 Amount: {{2}} MET
👤 From: {{3}}
🆔 Transaction ID: {{4}}
💼 New Balance: {{5}} MET

🔗 View dashboard: {{6}}

Thank you for accepting CampusCoin MET! 🪙
```

**Footer:**
```
Blockchain Centre Support
```

**Buttons:**
- Button 1: URL → "Merchant Dashboard" → `{{6}}`

**Variables:** 6
- {{1}} = Merchant name
- {{2}} = Amount
- {{3}} = Customer name
- {{4}} = Transaction ID
- {{5}} = New balance
- {{6}} = Dashboard URL

---

### Template 4: Lecturer Reward

**Template Name:** `campuscoin_reward`  
**Category:** UTILITY  
**Language:** English

**Header:** Text
```
🎉 REWARD APPROVED
```

**Body:**
```
Hi {{1}}, 👋

Your reward request has been approved!

📋 *Reward Details:*
💵 Amount: {{2}} MET
📝 Reason: {{3}}
💼 New Balance: {{4}} MET

🔗 View dashboard: {{5}}

Congratulations! 🎊
```

**Footer:**
```
CampusCoin Blockchain Centre
```

**Buttons:**
- Button 1: URL → "View Dashboard" → `{{5}}`

**Variables:** 5
- {{1}} = Student name
- {{2}} = Amount
- {{3}} = Reason
- {{4}} = New balance
- {{5}} = Dashboard URL

---

## 🔧 Technical Implementation

### Files Created

1. **`whatsapp_service.py`** - Main service module
   - Handles both Infobip and Gupshup
   - Built-in rate limiting (30 msgs/min)
   - Retry logic with exponential backoff
   - Phone number formatting

2. **Integration Points:**
   - `app.py` - Approval, merchant payments, lecturer rewards
   - `payment_routes.py` - Coin purchase confirmations

### How It Works

```python
# Example: Account approval in app.py
try:
    if user.profile and user.profile.mobile_number:
        whatsapp_service.send_approval_confirmation({
            'name': user.profile.full_name,
            'username': user.username,
            'mobile': user.profile.mobile_number,
            'role': user.role
        })
except Exception as whatsapp_error:
    print(f"⚠️ WhatsApp notification failed (non-blocking): {whatsapp_error}")
```

**Key Features:**
- ✅ Non-blocking (wrapped in try/except)
- ✅ Rate limited (2 seconds between messages)
- ✅ Auto-retry (3 attempts with backoff)
- ✅ Phone formatting (adds +91 for India)
- ✅ Detailed logging for debugging

---

## 🧪 Testing

### Local Testing

1. **Without WhatsApp (default):**
```bash
python3 app.py
# WhatsApp notifications will be skipped (not configured)
```

2. **With WhatsApp (Infobip):**
```bash
# Create .env file
echo "WHATSAPP_PROVIDER=infobip" >> .env
echo "INFOBIP_API_KEY=your_test_key" >> .env
echo "INFOBIP_WHATSAPP_NUMBER=919980557785" >> .env
echo "BASE_URL=http://localhost:5000" >> .env

python3 app.py
```

3. **Test Flow:**
   - Register with your real mobile number
   - Login as "Blockchain Centre" / password
   - Approve your account
   - Check WhatsApp for confirmation

### Production Testing on Vercel

1. Add all environment variables in Vercel
2. Redeploy
3. Register test account with your mobile
4. Approve and check WhatsApp
5. Test coin purchase with Razorpay test mode
6. Test merchant payment
7. Test lecturer reward

---

## 🐛 Troubleshooting

### Issue: "WhatsApp not configured - skipping notification"
**Solution:** Environment variables not set. Add them in Vercel and redeploy.

### Issue: "Template not found"
**Solution:** 
- Template not approved by Meta/WhatsApp yet (wait 24-48 hours)
- Template name mismatch (check exact name in portal)
- Update `INFOBIP_TEMPLATE_NAME` or `GUPSHUP_TEMPLATE_ID`

### Issue: "Rate limit exceeded" (Error 7032)
**Solution:** 
- Built-in rate limiter should prevent this
- For manual batches, add 2-second delay between messages
- Infobip/Gupshup limit: ~30 messages/minute

### Issue: "Invalid phone number"
**Solution:**
- Service auto-formats to +91XXXXXXXXXX
- Verify mobile_number in database has 10 digits
- Check UserProfile table: `SELECT mobile_number FROM user_profile;`

### Issue: Message sent but not received
**Solution:**
- Check provider portal logs (Infobip Messages → Logs)
- Verify recipient has WhatsApp installed
- Check if template is approved
- Test with different phone number

### Issue: Variables not populating in message
**Solution:**
- Count placeholders in template (must match exactly)
- Check order of variables in code vs template
- Verify template approved with current variable count

---

## 💰 Cost Estimates

### Infobip (Global)
- Trial: 100 free messages
- After: ~$0.05/message (varies by region)
- 1000 messages = ~$50

### Gupshup (India)
- ₹0.25-0.35 per message
- 1000 messages = ₹250-350
- **More affordable for India!**

### CampusCoin Scenario
Assuming 500 students:
- 500 approvals = ₹125-175
- ~200 purchases/month = ₹50-70
- ~1000 merchant payments/month = ₹250-350
- ~50 lecturer rewards/month = ₹12-17

**Monthly estimate:** ₹437-612 (~$5-7)

**Budget safeguard:** Set monthly limit in provider portal.

---

## 📊 Monitoring & Analytics

### Check Message Status

**Infobip:**
1. Login → Messages → Logs
2. Filter by date/status
3. View delivery reports

**Gupshup:**
1. Login → Analytics
2. Message Status dashboard
3. Export reports

### Python Logs

Check Vercel function logs:
```bash
vercel logs --follow
```

Look for:
- `📱 Sending approval WhatsApp to 919876543210`
- `✅ WhatsApp sent successfully via Infobip`
- `⚠️ WhatsApp notification failed (non-blocking)`

### Metrics to Track
- Total messages sent
- Delivery rate (%)
- Failed messages
- Average delivery time
- Cost per message

---

## 🔒 Security & Best Practices

### API Keys
- ✅ Store in environment variables only
- ✅ Never commit to git
- ✅ Use different keys for test/production
- ✅ Rotate keys every 6 months

### Rate Limiting
- ✅ Built-in: 2 seconds between messages
- ✅ Max 30/minute (provider limit)
- ✅ Use queues for large batches

### Phone Numbers
- ✅ Validate format before sending
- ✅ Add country code (+91)
- ✅ Store in encrypted database column (optional)

### Error Handling
- ✅ Non-blocking (never fail main operation)
- ✅ Retry 3 times with backoff
- ✅ Log all failures for review

---

## 🎓 Advanced Features (Future)

### Batch Sending
For bulk notifications (e.g., event announcements):

```python
# Create api/send-batch-whatsapp.py
from whatsapp_service import whatsapp_service
import time

def send_to_all_students(message_data):
    students = User.query.filter_by(role='student', is_approved=True).all()
    
    for student in students:
        if student.profile and student.profile.mobile_number:
            try:
                whatsapp_service.send_custom_message({
                    'name': student.profile.full_name,
                    'mobile': student.profile.mobile_number,
                    'message': message_data
                })
                time.sleep(2)  # Rate limit
            except Exception as e:
                print(f"Failed for {student.username}: {e}")
```

### Custom Templates
Add more templates for:
- 🎓 Course enrollment confirmations
- 📢 Event announcements
- ⚠️ Low balance alerts
- 🎉 Monthly leaderboard winners

### Two-Way Messaging
- Enable replies in WhatsApp
- Handle webhooks for delivery status
- Process user responses

---

## ✅ Production Checklist

Before going live with WhatsApp:

- [ ] Provider account created and verified
- [ ] All 4 templates created and approved by Meta
- [ ] Templates tested with personal mobile
- [ ] Environment variables added to Vercel
- [ ] Deployed and redeployed
- [ ] Test registration → approval flow
- [ ] Test coin purchase → payment confirmation
- [ ] Test merchant payment notification
- [ ] Test lecturer reward notification
- [ ] Verify all phone numbers have 10 digits in database
- [ ] Set spending limit in provider portal
- [ ] Monitor logs for first 24 hours
- [ ] Document troubleshooting in team wiki

---

## 📞 Support

### Provider Support

**Infobip:**
- Email: support@infobip.com
- Docs: https://www.infobip.com/docs/whatsapp
- Portal: https://portal.infobip.com/

**Gupshup:**
- Email: support@gupshup.io
- Docs: https://docs.gupshup.io/
- Portal: https://www.gupshup.io/developer/home

### CampusCoin Support
- Email: studev.kiran@gmail.com
- Mobile: +91 9353 469919

---

## 📚 Additional Resources

### WhatsApp Business Policies
- Template Guidelines: https://developers.facebook.com/docs/whatsapp/message-templates/guidelines
- Messaging Limits: https://developers.facebook.com/docs/whatsapp/messaging-limits
- Best Practices: https://developers.facebook.com/docs/whatsapp/pricing

### Python Libraries Used
- `requests` - HTTP client
- `time` - Rate limiting
- `os` - Environment variables
- `logging` - Debug logging

---

## 🎉 Success Metrics

After implementation, you should see:

- ✅ 95%+ delivery rate
- ✅ Messages delivered within 5 seconds
- ✅ Zero main operation failures due to WhatsApp
- ✅ Reduced "Did my payment work?" support tickets
- ✅ Higher user satisfaction scores

---

**Implementation Status:** ✅ Ready to deploy  
**Tested:** Local environment  
**Documentation:** Complete  
**Support:** Available

Ready to enhance CampusCoin with real-time WhatsApp notifications! 🚀
