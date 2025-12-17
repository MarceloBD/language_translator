# Supabase Setup Guide

This guide will help you set up Supabase for the OCR Translation System.

## 1. Create Supabase Project

1. Go to [supabase.com](https://supabase.com) and sign up/login
2. Click "New Project"
3. Enter project details:
   - Name: `ocr-translation`
   - Database Password: (save this securely)
   - Region: Choose closest to your users
4. Wait for project to be created (~2 minutes)

## 2. Get API Keys

From your Supabase Dashboard:

1. Go to **Settings** → **API**
2. Copy these values to your `.env` file:
   - `SUPABASE_URL`: Project URL
   - `SUPABASE_KEY`: `anon` public key (for frontend)
   - `SUPABASE_SERVICE_ROLE_KEY`: `service_role` key (for backend only!)

## 3. Run Database Migrations

1. Go to **SQL Editor** in Supabase Dashboard
2. Create a new query
3. Copy and paste the contents of `migrations/001_initial_schema.sql`
4. Click **Run**

## 4. Enable Authentication Providers

### Google OAuth

1. Go to **Authentication** → **Providers** → **Google**
2. Enable Google provider
3. Get credentials from [Google Cloud Console](https://console.cloud.google.com):
   - Create a new project or use existing
   - Go to **APIs & Services** → **Credentials**
   - Create **OAuth 2.0 Client ID**
   - Application type: **Web application**
   - Authorized redirect URIs:
     - `https://<your-project>.supabase.co/auth/v1/callback`
4. Copy Client ID and Client Secret to Supabase

### Apple Sign In

1. Go to **Authentication** → **Providers** → **Apple**
2. Enable Apple provider
3. You need an [Apple Developer Account](https://developer.apple.com):
   - Create an App ID with Sign In with Apple capability
   - Create a Services ID
   - Create a Key for Sign In with Apple
4. Enter the credentials in Supabase:
   - Services ID
   - Key ID
   - Private Key
   - Team ID

## 5. Configure Redirect URLs

In **Authentication** → **URL Configuration**:

- Site URL: `http://localhost:8081` (development)
- Redirect URLs:
  - `http://localhost:8081/**`
  - `exp://localhost:8081`
  - `ocr-translation://`
  - Your production URLs

## 6. Set Up Cron Job for Monthly Reset

To reset monthly usage, set up a cron job:

1. Go to **Database** → **Functions**
2. The `reset_monthly_usage()` function is already created
3. Use Supabase Edge Functions or external cron to call it monthly:

```sql
SELECT public.reset_monthly_usage();
```

Or use [pg_cron extension](https://supabase.com/docs/guides/database/extensions/pg_cron):

```sql
-- Enable pg_cron (run as superuser)
CREATE EXTENSION IF NOT EXISTS pg_cron;

-- Schedule monthly reset (1st of each month at midnight UTC)
SELECT cron.schedule(
    'reset-monthly-usage',
    '0 0 1 * *',
    'SELECT public.reset_monthly_usage()'
);
```

## 7. Environment Variables

Add these to your backend `.env`:

```env
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key

# Stripe (set up in Stripe dashboard)
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PUBLISHABLE_KEY=pk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...

# Frontend URL for redirects
FRONTEND_URL=http://localhost:8081
```

Add these to your frontend config:

```typescript
// constants/config.ts
export const SUPABASE_URL = 'https://your-project.supabase.co';
export const SUPABASE_ANON_KEY = 'your-anon-key';
export const STRIPE_PUBLISHABLE_KEY = 'pk_test_...';
```

## 8. Testing

Test the setup:

1. **Database**: Run a test query in SQL Editor:
   ```sql
   SELECT * FROM public.check_user_credits('some-uuid');
   ```

2. **Auth**: Try signing up with Google in your app

3. **RLS**: Verify policies are working by testing API calls

## Troubleshooting

### "User not found" after signup
- Check that the `handle_new_user` trigger is active
- Verify the trigger function has SECURITY DEFINER

### OAuth redirect issues
- Verify redirect URLs are correctly configured
- Check that your app's URL scheme is registered

### RLS blocking queries
- Check that the JWT token contains the correct `sub` (user ID)
- Test with service role key to bypass RLS for debugging

## Security Notes

⚠️ **NEVER expose your `service_role` key in frontend code!**

- `anon` key: Safe for frontend, respects RLS
- `service_role` key: Backend only, bypasses RLS

## Database Schema Diagram

```
┌──────────────┐       ┌──────────────────┐
│  auth.users  │       │   public.users   │
├──────────────┤       ├──────────────────┤
│ id (PK)      │──────▶│ id (PK, FK)      │
│ email        │       │ email            │
│ ...          │       │ full_name        │
└──────────────┘       │ avatar_url       │
                       └────────┬─────────┘
                                │
        ┌───────────────────────┼───────────────────────┐
        │                       │                       │
        ▼                       ▼                       ▼
┌───────────────┐    ┌──────────────────┐    ┌──────────────────┐
│ subscriptions │    │ credit_balances  │    │ credit_trans...  │
├───────────────┤    ├──────────────────┤    ├──────────────────┤
│ id (PK)       │    │ id (PK)          │    │ id (PK)          │
│ user_id (FK)  │    │ user_id (FK)     │    │ user_id (FK)     │
│ stripe_*      │    │ monthly_quota    │    │ transaction_type │
│ tier          │    │ monthly_used     │    │ pages            │
│ status        │    │ bonus_credits    │    │ amount_cents     │
│ ...           │    │ ...              │    │ ...              │
└───────────────┘    └──────────────────┘    └──────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │  usage_records   │
                       ├──────────────────┤
                       │ id (PK)          │
                       │ user_id (FK)     │
                       │ pages_used       │
                       │ source_language  │
                       │ target_language  │
                       │ ...              │
                       └──────────────────┘
```

