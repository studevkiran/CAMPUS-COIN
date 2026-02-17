# Vercel Deployment Notes

## Database Configuration

The app now supports multiple database configurations:

### Local Development
- Uses SQLite in `instance/` folder
- Data persists between runs

### Vercel (Serverless)
- Uses SQLite in `/tmp/` (writable on Vercel)
- ⚠️ **WARNING**: Data in `/tmp` is ephemeral and resets with each deployment
- For production, set `DATABASE_URL` environment variable to a hosted database

### Production (Recommended)
Set the `DATABASE_URL` environment variable to a hosted PostgreSQL database:
- Vercel Postgres
- Neon
- Supabase
- Railway
- Any PostgreSQL/MySQL provider

Example:
```
DATABASE_URL=postgresql://user:pass@host:5432/dbname
```

## Vercel Environment Variables

Set these in your Vercel project settings:
- `SECRET_KEY` - A secure random string for Flask sessions
- `DATABASE_URL` - (Optional) Production database URL
