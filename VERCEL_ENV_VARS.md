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
