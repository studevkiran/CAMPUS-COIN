# Production Deployment Troubleshooting Guide

## Recent Fixes Applied

### 1. Database Connection Issue ✅
**Problem:** `psycopg2.ProgrammingError: invalid dsn: invalid connection option "supa"`

**Root Cause:** Vercel environment variables contain Supabase-specific parameters that psycopg2 doesn't recognize.

**Solution:** Added URL parameter filtering to keep only standard PostgreSQL connection options (sslmode, connect_timeout, etc.).

### 2. Login Form Submission Issue ✅
**Problem:** Form inputs were `readonly`, preventing proper form submission in production.

**Solution:** 
- Removed `readonly` attribute from username/password inputs
- Added `required` attribute for form validation
- Inputs are now editable but auto-filled by JavaScript

### 3. Session Configuration ✅
**Problem:** Sessions weren't properly configured for HTTPS/serverless environments.

**Solution:** Added production-ready session settings:
```python
SESSION_COOKIE_SECURE = True  # HTTPS only
SESSION_COOKIE_HTTPONLY = True  # Prevent XSS
SESSION_COOKIE_SAMESITE = 'Lax'  # CSRF protection
PERMANENT_SESSION_LIFETIME = 3600  # 1 hour sessions
```

## Vercel Environment Variables Checklist

Go to: **Vercel Dashboard → Your Project → Settings → Environment Variables**

Ensure these are set:

```env
# Required for all environments (Production, Preview, Development)
SECRET_KEY=8d4243d23ee1a76ccb45c0bc527c87afdc8cb617355b0b8f942259aff48d9ad5
POSTGRES_URL=postgres://postgres.ysgmdzxvvcwibpyqslzj:1ddvGvjKd8YbOOY6@aws-1-us-east-1.pooler.supabase.com:5432/postgres?sslmode=require
RAZORPAY_KEY_ID_TEST=rzp_test_SHK8zCzMGXdfCU
RAZORPAY_KEY_SECRET_TEST=your_secret_key_here
VERCEL=1
```

**Important:** After adding/changing environment variables, you must **redeploy** the project!

## Testing Endpoints

### 1. Health Check
```bash
curl https://campus-coin-kohl.vercel.app/health
```

Expected response:
```json
{
  "status": "ok",
  "database": "Connected - 18 users",
  "secret_key_set": true,
  "secret_key_length": 64,
  "environment": "1",
  "session_config": {
    "secure": true,
    "httponly": true,
    "samesite": "Lax"
  }
}
```

### 2. Login Test
```bash
curl -X POST https://campus-coin-kohl.vercel.app/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=Student 1&password=123456" \
  -c cookies.txt \
  -L
```

Should redirect to dashboard (HTTP 302).

## Login Credentials

**Default Password for ALL users:** `123456`

### Quick Test Users:
- **Student:** Student 1
- **Lecturer:** Arvind G
- **Bank:** Blockchain Centre
- **Principal:** Dr. Chandrajit Mohan
- **Merchant:** Library

## Common Issues

### Issue: "An error occurred during login"
**Check:**
1. Vercel environment variables are set correctly
2. SECRET_KEY matches between local and production
3. Database connection is working (check /health endpoint)
4. User exists in production database

### Issue: Login page shows but won't submit
**Check:**
1. Browser console for JavaScript errors
2. Network tab for POST request status
3. Form inputs are filled (select role, then user)

### Issue: Colors look different from localhost
**Fix Applied:**
- Pinned Tailwind CSS to version 3.4.1
- Ensures consistent rendering across environments
- CDN version may have slight variations from local builds

### Issue: Database shows "Error" in health check
**Possible Causes:**
1. POSTGRES_URL not set in Vercel
2. POSTGRES_URL contains invalid parameters
3. Supabase database is paused (free tier auto-pauses after inactivity)
4. Network/firewall blocking connection

**Solution:** Check Vercel logs and Supabase dashboard

## Monitoring Production

### View Logs
1. Go to Vercel Dashboard
2. Click on your project
3. Go to "Deployments" tab
4. Click latest deployment
5. Click "View Function Logs"

### Check Database
1. Go to Supabase Dashboard: https://supabase.com/dashboard
2. Click your project
3. Go to "Table Editor"
4. Verify "user" table has 18 records
5. Check "Connection Pooler" status (should be green)

## Next Steps After Deployment

1. ✅ Wait ~60 seconds for Vercel deployment
2. ✅ Test /health endpoint
3. ✅ Test login with "Student 1" / "123456"
4. ✅ Verify dashboard loads after login
5. ⏳ Add live Razorpay keys for production payments
6. ⏳ Complete Razorpay KYC for live mode

## Support Commands

```bash
# Check current deployment status
vercel ls

# View build logs
vercel logs

# Test health endpoint
curl https://campus-coin-kohl.vercel.app/health | python -m json.tool

# Test login (verbose)
curl -v -X POST https://campus-coin-kohl.vercel.app/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=Student 1&password=123456"
```

## Files Modified in Latest Push

1. `app.py` - Database URL filtering, session config, health endpoint
2. `auth.py` - Error handling, input validation  
3. `templates/login.html` - Removed readonly, added required
4. `templates/base.html` - Pinned Tailwind version
5. `CREDENTIALS.md` - User credentials reference
