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
