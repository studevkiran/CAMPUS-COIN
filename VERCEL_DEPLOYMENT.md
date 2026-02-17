# Vercel Deployment Guide

## 🚀 Quick Setup (Step-by-Step)

### Step 1: Create Vercel Postgres Database

1. Go to your Vercel dashboard: https://vercel.com/dashboard
2. Select your project (campus-coin)
3. Click **Storage** tab
4. Click **Create Database**
5. Select **Postgres**
6. Choose a name (e.g., "campus-coin-db")
7. Click **Create**

✅ Vercel automatically adds `POSTGRES_URL` to your environment variables!

### Step 2: Add Secret Key

1. In your Vercel project, go to **Settings** → **Environment Variables**
2. Add variable:
   - **Name**: `SECRET_KEY`
   - **Value**: Generate a random string (e.g., run `python -c "import secrets; print(secrets.token_hex(32))"`)
   - **Environment**: All (Production, Preview, Development)
3. Click **Save**

### Step 3: Deploy

Your app will automatically redeploy with the new environment variables!

### Step 4: Initialize Database Tables

After deployment, run this locally (with your Vercel Postgres URL):

```bash
# Get your POSTGRES_URL from Vercel dashboard → Settings → Environment Variables
export POSTGRES_URL="your-postgres-url-from-vercel"

# Install dependencies if needed
pip install -r requirements.txt

# Create database tables
python setup_production_db.py

# (Optional) Seed initial users
python seed_users.py
```

🎉 **Done!** Your app is now live with a production database!

---

## Database Configuration Details

The app automatically detects and uses the correct database:

### Local Development
- Uses SQLite in `instance/` folder
- Data persists between runs
- No setup needed

### Vercel with Postgres
- Uses `POSTGRES_URL` environment variable
- Data persists across deployments
- **This is what you want for production!**

### Vercel without Database (Fallback)
- Uses SQLite in `/tmp/` (writable on Vercel)
- ⚠️ **WARNING**: Data resets with each deployment
- Only for testing, not production

---

## Alternative Database Providers

If you don't want to use Vercel Postgres, these also work:

### Neon (Free Tier)
1. Sign up at https://neon.tech
2. Create a project
3. Copy connection string
4. Add to Vercel as `DATABASE_URL`

### Supabase (Free Tier)
1. Sign up at https://supabase.com
2. Create a project
3. Go to Settings → Database → Connection String
4. Copy and add to Vercel as `DATABASE_URL`

### Railway (Free Tier)
1. Sign up at https://railway.app
2. Create PostgreSQL database
3. Copy connection string
4. Add to Vercel as `DATABASE_URL`

---

## Troubleshooting

### "Read-only file system" error
✅ Fixed! The app now uses `/tmp` for SQLite on Vercel or connects to Postgres.

### "Table doesn't exist" error
Run the setup script: `python setup_production_db.py`

### Can't connect to database
- Check `POSTGRES_URL` is set in Vercel environment variables
- Make sure it starts with `postgresql://` (not `postgres://` - the app auto-fixes this)

### Database URL format
```
postgresql://username:password@host:port/database_name
```

Example:
```
postgresql://user:pass123@ep-cool-name.us-east-1.aws.neon.tech:5432/campuscoin
```
