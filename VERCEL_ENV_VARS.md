# Add These to Vercel Environment Variables

Go to: https://vercel.com/dashboard → Your Project → Settings → Environment Variables

Add these 2 variables:

## 1. POSTGRES_URL
```
postgres://postgres.ysgmdzxvvcwibpyqslzj:1ddvGvjKd8YbOOY6@aws-1-us-east-1.pooler.supabase.com:5432/postgres?sslmode=require
```
- Environment: Production, Preview, Development (select all)

## 2. SECRET_KEY
```
8d4243d23ee1a76ccb45c0bc527c87afdc8cb617355b0b8f942259aff48d9ad5
```
- Environment: Production, Preview, Development (select all)

After adding both, click "Redeploy" to apply the changes.

---

## Razorpay Variables (Required for Payments)

Add these environment variables in Vercel:

### Test mode (recommended until Razorpay approves website)
```
RAZORPAY_MODE=test
RAZORPAY_KEY_ID_TEST=rzp_test_xxxxxxxxxxxxxxxx
RAZORPAY_KEY_SECRET_TEST=your_test_secret_here
```

### Live mode (only after website/account approval)
```
RAZORPAY_KEY_ID_LIVE=rzp_live_xxxxxxxxxxxxxxxx
RAZORPAY_KEY_SECRET_LIVE=your_live_secret_here
```

Use `RAZORPAY_MODE=live` only in production after approval.

---

## Razorpay Website Submission Checklist (for this project)

Before submitting website for official key approval:

- Keep site live and fully functional.
- Show MET product information and pricing clearly.
- Keep business name consistent across all pages/policies.
- Add support email and phone number.
- Include policy pages (Privacy, Terms, Refund/Cancellation).

Suggested business naming consistency:
- Brand Name: **CampusCoin MET**
- Use same name on Razorpay profile + website pages.

---

## Supabase Auth Variables (Email/Password Login)

Add these variables in Vercel and local `.env`:

```
SUPABASE_URL=https://YOUR_PROJECT_ID.supabase.co
SUPABASE_ANON_KEY=your_supabase_anon_key
```

Notes:
- Login flow now uses Supabase Email/Password when these are configured.
- Users can type username or email on login page; username resolves to profile email internally.
- Keep phone number in profile for contact/notifications (not OTP login yet).

Run DB migration once for local database:

```bash
python3 migrate_supabase_uid.py
```

---

## WhatsApp Notifications (Optional - Enhances User Experience)

CampusCoin can send WhatsApp confirmations for:
- ✅ Account approval notifications
- ✅ Payment confirmations (coin purchases)
- ✅ Merchant payment receipts
- ✅ Lecturer reward approvals

### Choose Your Provider

**Option 1: Infobip (Global, Good for Testing)**
- Free trial: 100 messages
- Cost after: ~$0.05/message
- Sign up: https://www.infobip.com/

```bash
WHATSAPP_PROVIDER=infobip
INFOBIP_API_KEY=your_api_key_here
INFOBIP_BASE_URL=api.infobip.com
INFOBIP_WHATSAPP_NUMBER=919980557785  # Your WhatsApp Business number
INFOBIP_TEMPLATE_NAME=campuscoin_notification
BASE_URL=https://campus-coin-kohl.vercel.app
```

**Option 2: Gupshup (India, Better for Production)**
- Cost: ₹0.25-0.35/message
- Fast approval (2-4 hours)
- Sign up: https://www.gupshup.io/

```bash
WHATSAPP_PROVIDER=gupshup
GUPSHUP_API_KEY=your_gupshup_api_key
GUPSHUP_APP_NAME=your_app_name
GUPSHUP_TEMPLATE_ID=campuscoin_notification
BASE_URL=https://campus-coin-kohl.vercel.app
```

### Setup Steps

1. **Sign up** with chosen provider (Infobip or Gupshup)
2. **Create WhatsApp template** (see template examples below)
3. **Wait for Meta/WhatsApp approval** (24-48 hours)
4. **Add environment variables** to Vercel
5. **Test** with your mobile number

### Template Examples

**Template Name:** `campuscoin_notification`

**For Approval:**
```
✅ ACCOUNT APPROVED

Hi {{1}},
Your CampusCoin account has been approved!

Username: {{2}}
Role: {{3}}

Login now: {{4}}
```

**For Payment:**
```
💰 PAYMENT RECEIVED

Hi {{1}},
You received {{2}} MET tokens!

From: {{3}}
New Balance: {{4}} MET

View dashboard: {{5}}
```

### Notes

- WhatsApp notifications are **optional** - CampusCoin works fine without them
- If not configured, notifications are skipped (non-blocking)
- Rate limited to 30 messages/minute automatically
- All notifications include retry logic (3 attempts)
- Budget estimate: ₹1,000 for ~3,000 notifications with Gupshup

---

## Login Credentials (After Deployment)

### Admin/Bank
- Username: `Blockchain Centre`
- Password: `password`

### Principal
- Username: `Dr. Chandrajit Mohan`
- Password: `password`

### Lecturer (example)
- Username: `Arvind G`
- Password: `password`

### Student (example)
- Username: `Student 1`
- Password: `password`

### Merchant (example)
- Username: `Library`
- Password: `password`

⚠️ **Change these default passwords in production!**
