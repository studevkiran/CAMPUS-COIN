# 📱 CampusCoin WhatsApp Templates - Ready to Register

Copy these templates exactly into your Infobip portal and submit for approval.

---

## 📝 How to Register Templates in Infobip

1. Login to Infobip Portal: https://portal.infobip.com/
2. Go to: **Channels → WhatsApp → Templates**
3. Click: **Create Template**
4. Copy the template details below
5. **For Header:** Select "IMAGE" type and upload your image (800x418px recommended)
   - Or select "TEXT" if you don't have images yet
6. Submit for approval
7. Wait 24-48 hours for Meta/WhatsApp approval

### 📸 Header Image Guidelines

- **Recommended Size:** 800 x 418 pixels (1.91:1 aspect ratio)
- **Max File Size:** 5MB
- **Formats:** JPG, PNG
- **Content:** Professional, relevant to notification type
- **Tip:** Use free tools like Canva to create simple branded images

**Image Ideas:**
- Template 1: ✅ Checkmark icon, approval badge, Campus Coin logo
- Template 2: 💰 Coins, payment success icon, transaction graphic
- Template 3: 🛒 Shopping/merchant icon, POS terminal, receipt
- Template 4: 🎉 Trophy, celebration, reward badge

---

## Template 1: Account Approval Notification

### Basic Info
- **Template Name:** `campuscoin_approval`
- **Template ID:** `1455740475961471`
- **Category:** UTILITY
- **Language:** English (en)
- **Status:** ✅ Active - Quality pending

### Header
**Type:** IMAGE

**✅ Generated Image URL:**
```
https://res.cloudinary.com/dnai1dz03/image/upload/v1771841905/Gemini_Generated_Image_29dz3i29dz3i29dz_1_ackg52.png
```

**How to Use:**
1. Download the image from URL above
2. Upload in Infobip portal when creating template

**Alternative - TEXT Header (if image doesn't work):**
```
Account Approved ✅
```

### Body
```
Hi {{1}},

Your CampusCoin account has been approved by the MET Blockchain Centre!

Account Details:
🆔 Username: {{2}}
👔Role: {{3}}

Login now to start using Campus Coin!
```

### Footer
```
CampusCoin - MET Blockchain Centre
```

### Buttons
**⚠️ NOTE:** Template registered WITHOUT button (to avoid parameter errors)

### Variables Summary
- `{{1}}` = User name
- `{{2}}` = Username
- `{{3}}` = User role

**Total:** 3 body parameters only

### Sample Values for Testing
```
{{1}} = Kiran
{{2}} = kiran123
{{3}} = Student
```

### Working Code Example
```python
payload = {
    'messages': [{
        'from': '917892045223',
        'to': '919353469919',
        'content': {
            'templateName': 'campuscoin_approval',
            'templateData': {
                'header': {
                    'type': 'IMAGE',
                    'mediaUrl': 'https://res.cloudinary.com/dnai1dz03/image/upload/v1771841905/Gemini_Generated_Image_29dz3i29dz3i29dz_1_ackg52.png'
                },
                'body': {
                    'placeholders': ['Kiran', 'kiran123', 'Student']
                }
            },
            'language': 'en'
        }
    }]
}
```

**⚠️ IMPORTANT:** Template has IMAGE header - you MUST include the header data in templateData!

---

## Template 2: Payment/Token Confirmation

### Basic Info
- **Template Name:** `campuscoin_payment`
- **Category:** UTILITY
- **Language:** English (en)

### Header
**Type:** IMAGE

**✅ Generated Image URL:**
```
https://res.cloudinary.com/dnai1dz03/image/upload/v1771841912/Gemini_Generated_Image_nli0p7nli0p7nli0_1_1_aoemtr.png
```

**How to Use:**
1. Download the image from URL above
2. Upload in Infobip portal when creating template

**Alternative - TEXT Header (if image doesn't work):**
```
Payment Received 💰
```

### Body
```
Hi *{{1}}*,

You received MET tokens!

*Transaction Details:*
💵 Amount: {{2}} MET
👤 From: {{3}}
🆔 ID: {{4}}
💼 Balance: {{5}} MET

View your dashboard for details.
```

### Footer
```
Campus Coin
```

### Buttons (Optional)
- **Button 1:** URL
  - Text: `View Dashboard`
  - URL: `{{1}}`
  - Variable: `{{1}}` = Dashboard URL

### Variables Summary
- `{{1}}` = User name
- `{{2}}` = Amount
- `{{3}}` = From user
- `{{4}}` = Transaction ID
- `{{5}}` = New balance
- Button `{{1}}` = Dashboard URL

### Sample Values for Testing
```
{{1}} = Kiran
{{2}} = 100
{{3}} = Razorpay Purchase
{{4}} = TXN123456
{{5}} = 250
Button {{1}} = https://campus-coin-kohl.vercel.app/dashboard
```

---

## Template 3: Merchant Payment Receipt

### Basic Info
- **Template Name:** `campuscoin_merchant`
- **Category:** UTILITY
- **Language:** English (en)

### Header
**Type:** IMAGE

**✅ Generated Image URL:**
```
https://res.cloudinary.com/dnai1dz03/image/upload/v1771841912/Gemini_Generated_Image_nli0p7nli0p7nli0_1_1_aoemtr.png
```

**How to Use:**
1. Download the image from URL above
2. Upload in Infobip portal when creating template

**Alternative - TEXT Header (if image doesn't work):**
```
Payment Received 🛒
```

### Body
```
Hi *{{1}}*,

You received a payment in MET tokens!

*Transaction Details:*
💵 Amount: {{2}} MET
👤 From: {{3}}
🆔 ID: {{4}}
💼 New Balance: {{5}} MET

Thank you for accepting Campus Coin!
```

### Footer
```
Blockchain Centre Support
```

### Buttons (Optional)
- **Button 1:** URL
  - Text: `Merchant Dashboard`
  - URL: `{{1}}`
  - Variable: `{{1}}` = Dashboard URL

### Variables Summary
- `{{1}}` = Merchant name
- `{{2}}` = Amount
- `{{3}}` = Customer name
- `{{4}}` = Transaction ID
- `{{5}}` = New balance
- Button `{{1}}` = Dashboard URL

### Sample Values for Testing
```
{{1}} = Library Shop
{{2}} = 50
{{3}} = Kiran Student
{{4}} = MERCH789
{{5}} = 300
Button {{1}} = https://campus-coin-kohl.vercel.app/merchant-dashboard
```

---

## Template 4: Student Payment Sent

### Basic Info
- **Template Name:** `campuscoin_student_payment`
- **Template ID:** `1445708670502922`
- **Category:** UTILITY
- **Language:** English (en)
- **Status:** ✅ Active - Quality pending

### Header
**Type:** IMAGE

**✅ Generated Image URL:**
```
https://res.cloudinary.com/dnai1dz03/image/upload/v1771841912/Gemini_Generated_Image_nli0p7nli0p7nli0_1_1_aoemtr.png
```

**How to Use:**
1. Download the image from URL above
2. Upload in Infobip portal when creating template

**Alternative - TEXT Header (if image doesn't work):**
```
Payment Sent ✅
```

### Body
```
Hi {{1}},

Payment sent successfully!

Transaction Details:
💸 Amount: {{2}} MET
🛒 To: {{3}}
🆔 ID: {{4}}
💼 New Balance: {{5}} MET

Thank you for using Campus Coin!
```

### Footer
```
CampusCoin - MET Blockchain Centre
```

### Buttons (Optional)
- **Button 1:** URL
  - Text: `View Dashboard`
  - URL: `{{1}}`
  - Variable: `{{1}}` = Dashboard URL

### Variables Summary
- `{{1}}` = Student name
- `{{2}}` = Amount sent
- `{{3}}` = Merchant name
- `{{4}}` = Transaction ID
- `{{5}}` = New balance (after deduction)
- Button `{{1}}` = Dashboard URL

### Sample Values for Testing
```
{{1}} = Kiran
{{2}} = 50
{{3}} = Canteen
{{4}} = TXN_SEND_789
{{5}} = 200
Button {{1}} = https://campus-coin-kohl.vercel.app/dashboard
```

---

## Template 5: Lecturer Reward Approval

### Basic Info
- **Template Name:** `campuscoin_reward`
- **Category:** UTILITY
- **Language:** English (en)

### Header
**Type:** IMAGE

**✅ Generated Image URL:**
```
https://res.cloudinary.com/dnai1dz03/image/upload/v1771841905/Gemini_Generated_Image_29dz3i29dz3i29dz_1_ackg52.png
```

**How to Use:**
1. Download the image from URL above
2. Upload in Infobip portal when creating template

**Alternative - TEXT Header (if image doesn't work):**
```
Reward Approved 🎉
```

### Body
```
Hi *{{1}}*,

Your reward request has been approved!

*Reward Details:*
💵 Amount: {{2}} MET
📝 Reason: {{3}}
💼 New Balance: {{4}} MET

Congratulations!
```

### Footer
```
Campus Coin Blockchain Centre
```

### Buttons (Optional)
- **Button 1:** URL
  - Text: `View Dashboard`
  - URL: `{{1}}`
  - Variable: `{{1}}` = Dashboard URL

### Variables Summary
- `{{1}}` = Student name
- `{{2}}` = Amount
- `{{3}}` = Reason
- `{{4}}` = New balance
- Button `{{1}}` = Dashboard URL

### Sample Values for Testing
```
{{1}} = Kiran
{{2}} = 75
{{3}} = Outstanding project work
{{4}} = 175
Button {{1}} = https://campus-coin-kohl.vercel.app/lecturer-dashboard
```

---

## 🔧 After Template Approval

Once Meta/WhatsApp approves your templates (24-48 hours), update your code:

### Update whatsapp_service.py

The current code sends **plain text** messages. After templates are approved, you need to send **template messages**.

**Current (Plain Text):**
```python
url = f"https://{self.infobip_base_url}/whatsapp/1/message/text"
payload = {
    'from': self.infobip_whatsapp_number,
    'to': phone,
    'content': {'text': message}
}
```

**✅ WORKING Template Messages (With IMAGE Header):**
```python
url = f"https://{self.infobip_base_url}/whatsapp/1/message/template"
payload = {
    'messages': [{
        'from': self.infobip_whatsapp_number,
        'to': phone,
        'content': {
            'templateName': 'campuscoin_approval',
            'templateData': {
                'header': {
                    'type': 'IMAGE',
                    'mediaUrl': 'https://res.cloudinary.com/dnai1dz03/image/upload/v1771841905/Gemini_Generated_Image_29dz3i29dz3i29dz_1_ackg52.png'
                },
                'body': {
                    'placeholders': [name, username, role]  # 3 params
                }
            },
            'language': 'en'
        }
    }]
}
```

**❌ Common Errors:**
- **Error 7008:** Parameter count mismatch OR missing header data for IMAGE template
- **Error 7010:** No session - use template API, not text API
- **Missing header:** If template has IMAGE header, you MUST include header in templateData

---

## 📋 Quick Reference - Variable Count

| Template | Variables in Body | Button Variables | Total | Category | Status |
|----------|-------------------|------------------|-------|----------|--------|
| campuscoin_approval | 3 (name, username, role) | 0 (no button) | 3 | Utility ✅ | ✅ Active |
| campuscoin_payment | 5 (name, amount, from, txn, balance) | 1 (dashboard URL) | 5 | Marketing | Pending |
| campuscoin_merchant | 5 (name, amount, from, txn, balance) | 1 (dashboard URL) | 5 | Marketing | Pending |
| campuscoin_student_payment | 5 (name, amount, to, txn, balance) | 1 (dashboard URL) | 5 | Utility ✅ | ✅ Active |
| campuscoin_reward | 4 (name, amount, reason, balance) | 1 (dashboard URL) | 4 | Marketing | Pending |

**Total Templates:** 5  
**Active Templates:** 2 (campuscoin_approval, campuscoin_student_payment)  
**Note:** Each placeholder ({{1}}, {{2}}, etc.) appears **only once** per template. Buttons use separate URL variables.

**Marketing vs Utility:** Both work fine! Utility is slightly cheaper per message, but you can update the 3 Marketing templates later if you want.

---

## ⚡ Faster Alternative: Use Simple Text (Testing Only)

While waiting for template approval, you can test with **Session Messages** (requires user to message you first):

1. Have test users send "Hi" to +91 7892045223 on WhatsApp
2. Within 24 hours, you can send them plain text messages
3. This opens a "session" and bypasses template requirement

**Limitation:** Only works for testing, not production scale.

---

## 🎯 Recommended Workflow

### Week 1 (Now)
1. ✅ Register all 4 templates in Infobip portal
2. ✅ Wait for Meta approval (24-48 hours)
3. ✅ Meanwhile, deploy CampusCoin without WhatsApp (works fine)

### Week 2 (After Approval)
1. ✅ Update `whatsapp_service.py` to use template endpoint
2. ✅ Update environment variable: `INFOBIP_TEMPLATE_NAME=campuscoin_approval`
3. ✅ Test with your number
4. ✅ Deploy to production

---

## 🚀 Next Steps

1. **Copy templates above** → Register in Infobip portal
2. **Submit for approval** → Meta will review (24-48h)
3. **For now:** Deploy CampusCoin without WhatsApp (fully functional)
4. **After approval:** Update code to use templates and redeploy

---

## 📞 Need Help?

**Infobip Support:**
- Portal: https://portal.infobip.com/
- Template Guide: https://www.infobip.com/docs/whatsapp/message-types
- Support: support@infobip.com

**Remember:** Template approval is required for business messaging. Plain text worked in the API test, but won't deliver until templates are approved or user initiates conversation.

---

**Status:** ✅ 2 Templates Active & Working  
**Active Templates:**
- ✅ campuscoin_approval (ID: 1455740475961471) - **TESTED & WORKING**
  - 3 body params: name, username, role
  - NO button (registered without button to avoid parameter errors)
- ✅ campuscoin_student_payment (ID: 1445708670502922) - **TESTED & WORKING**
  - 5 body params: name, amount, recipient, txn_id, balance

**Integration Status:**
- ✅ whatsapp_service.py updated to use template API
- ✅ Environment variables configured
- ✅ Test messages sent successfully
- ✅ Ready for production deployment

**Next Steps:**
1. ✅ Templates working - deploy to Vercel
2. Add same env vars to Vercel dashboard
3. Register remaining 3 templates (payment, merchant, reward) when needed

🚀 WhatsApp integration is LIVE and working!
