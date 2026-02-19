# Razorpay Payment Gateway Integration Guide

## 🚀 Quick Setup

### 1. Get Razorpay API Keys

#### For Testing:
1. Sign up at https://razorpay.com/
2. Go to **Settings** → **API Keys** → **Generate Test Key**
3. Copy your **Test Key ID** and **Test Key Secret**

#### For Production (Live):
1. Complete KYC verification on Razorpay dashboard
2. Activate your account
3. Go to **Settings** → **API Keys** → **Generate Live Key**
4. Copy your **Live Key ID** and **Live Key Secret**

### When can I generate official live keys?
- You can generate **live API keys only after website approval + account activation**.
- Before approval, use **test mode** keys for integration and demo flow.

---

## ✅ Website Approval (Important for Live Keys)

Razorpay typically checks these points before approving live usage:

1. Your website is **live and functional**.
2. Product/service information is clearly visible.
3. Business name is consistent across pages and policies.

### For this project demo (CampusCoin / MET)
Use one consistent public-facing name across all pages, for example:
- **Business name:** `CampusCoin MET`
- **Razorpay login email:** `studev.kiran@gmail.com`
- **Support phone on website:** `+91 9353 469919`

Ensure this same name appears in:
- Home page branding
- Terms & Conditions page
- Privacy Policy page
- Refund/Cancellation policy (if applicable)
- Contact/Support section

### Minimum pages to keep live for approval
- Home page (project purpose + what users can pay for)
- Pricing/Packages page (your MET top-up plans)
- Contact page (email + phone)
- Privacy Policy
- Terms & Conditions
- Refund/Cancellation Policy

### Can I use same API key on multiple websites?
- Razorpay keys are generally account-level and can work across approved properties.
- Additional websites should still be related to the same business model and may require review.

### Can I add another website later?
- Yes, after your primary site is live/approved.
- If replacing the old site, update website details in Razorpay dashboard.

---

## 🔧 Local Development Setup

### Step 1: Update `.env` file

Add these variables to your `.env` file:

```bash
# Razorpay Test Keys (for development)
RAZORPAY_MODE=test
RAZORPAY_KEY_ID_TEST=rzp_test_xxxxxxxxxxxxxxxx
RAZORPAY_KEY_SECRET_TEST=your_test_secret_key_here

# Razorpay Live Keys (for production - keep these secure!)
RAZORPAY_KEY_ID_LIVE=rzp_live_xxxxxxxxxxxxxxxx
RAZORPAY_KEY_SECRET_LIVE=your_live_secret_key_here
```

### Step 2: Install Dependencies

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Step 3: Update Database

```bash
# Run migration to add Payment model
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('✅ Payment table created')"
```

### Step 4: Test Locally

```bash
python app.py
```

Visit: http://localhost:5050/payment/buy-coins

---

## 🔐 Vercel Deployment Setup

### Step 1: Add Environment Variables to Vercel

Go to: **https://vercel.com/dashboard** → Your Project → **Settings** → **Environment Variables**

Add these variables:

#### For Testing (Development/Preview):
```
RAZORPAY_MODE = test
RAZORPAY_KEY_ID_TEST = rzp_test_xxxxxxxxxxxxxxxx
RAZORPAY_KEY_SECRET_TEST = your_test_secret_key_here
```
- Environment: **Development, Preview**

#### For Production:
```
RAZORPAY_MODE = live
RAZORPAY_KEY_ID_LIVE = rzp_live_xxxxxxxxxxxxxxxx
RAZORPAY_KEY_SECRET_LIVE = your_live_secret_key_here
```
- Environment: **Production**

### Step 2: Update Production Database

After deploying, run this locally to add Payment table:

```bash
export POSTGRES_URL="your-postgres-url-from-vercel"
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('✅ Payment table created in production')"
```

### Step 3: Configure Webhook (Optional but Recommended)

1. Go to Razorpay Dashboard → **Settings** → **Webhooks**
2. Add webhook URL: `https://your-domain.vercel.app/payment/webhook`
3. Select events: `payment.captured`, `payment.failed`
4. Save the webhook secret (you'll need to add it to env vars)

Add to Vercel:
```
RAZORPAY_WEBHOOK_SECRET = your_webhook_secret_here
```

---

## 🧪 Testing

### Test Mode Credit Cards

Use these test cards in **test mode**:

#### Success:
- **Card:** `4111 1111 1111 1111`
- **CVV:** Any 3 digits
- **Expiry:** Any future date

#### Failure:
- **Card:** `4000 0000 0000 0002`
- **CVV:** Any 3 digits
- **Expiry:** Any future date

### Test UPI:
- **UPI ID:** `success@razorpay`

### Test Wallet:
- Use any wallet in test mode (Paytm, PhonePe, etc.) - all will succeed

---

## 💰 Coin Packages

Current packages configured:

| Package | Amount | Coins | Bonus |
|---------|--------|-------|-------|
| Starter | ₹100 | 100 | - |
| Basic | ₹500 | 550 | 50 |
| Premium | ₹1000 | 1200 | 200 |
| Mega | ₹2000 | 2500 | 500 |

To modify packages, edit `COIN_PACKAGES` in [payment_routes.py](payment_routes.py)

---

## 🔄 Switching Between Test and Live Mode

### Method 1: Environment Variable
Change `RAZORPAY_MODE` in your `.env` or Vercel settings:
- `test` = Test mode (free testing, no real money)
- `live` = Live mode (real transactions)

### Method 2: Per-Environment
- **Development/Preview:** Always use `test` mode
- **Production:** Use `live` mode only after KYC verification

---

## 📊 Payment Flow

1. **User selects package** → Frontend calls `/payment/create-order`
2. **Order created** → Razorpay order ID generated and saved to database
3. **Razorpay checkout** → User completes payment on Razorpay
4. **Payment callback** → Frontend receives response
5. **Verify signature** → Backend verifies at `/payment/verify-payment`
6. **Credit coins** → User receives coins, payment marked SUCCESS

---

## 🛡️ Security Best Practices

✅ **Never expose secret keys** in frontend code
✅ **Always verify signatures** on backend before crediting coins
✅ **Use HTTPS** in production (Vercel provides this automatically)
✅ **Store keys** in environment variables, never in code
✅ **Enable webhooks** for reliable payment notifications
✅ **Test thoroughly** in test mode before going live

---

## 🚨 Common Issues & Solutions

### Issue: "Payment gateway not configured"
**Solution:** Check that `RAZORPAY_KEY_ID_TEST` and `RAZORPAY_KEY_SECRET_TEST` are set in `.env`

### Issue: "Invalid signature" error
**Solution:** Verify that you're using the correct key pair (test keys with test mode, live keys with live mode)

### Issue: Payment successful but coins not credited
**Solution:** Check `/payment/verify-payment` endpoint logs. Signature verification may have failed.

### Issue: "Read-only file system" on Vercel
**Solution:** Ensure you're using Supabase/PostgreSQL database, not SQLite

---

## 📱 User Access

Students can access payment pages:
1. Login as a student
2. Click "Buy Coins" from dashboard
3. Or visit: `/payment/buy-coins` directly

---

## 💳 Going Live Checklist

Before enabling live mode in production:

- [ ] Complete Razorpay KYC verification
- [ ] Activate live mode on Razorpay dashboard
- [ ] Generate live API keys
- [ ] Add live keys to Vercel production environment
- [ ] Set `RAZORPAY_MODE=live` for production only
- [ ] Configure webhook URL
- [ ] Test thoroughly with real small amounts
- [ ] Monitor first few transactions closely
- [ ] Have refund policy ready
- [ ] Update terms & conditions

---

## 🆘 Support

**Razorpay Documentation:** https://razorpay.com/docs/
**Razorpay Support:** https://razorpay.com/support/

**Campus-Coin Issues:**
- Check application logs in Vercel dashboard
- Review payment records in database
- Test in development environment first

---

## 📈 Monitoring

### Check Payment Success Rate:
```python
from models import Payment
total = Payment.query.count()
success = Payment.query.filter_by(status='SUCCESS').count()
print(f"Success Rate: {(success/total)*100:.2f}%")
```

### View Recent Payments:
```sql
SELECT * FROM payment 
ORDER BY created_at DESC 
LIMIT 10;
```

Access database via Supabase dashboard or SQL editor.
