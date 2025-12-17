# OCR Translation System

A full-stack application for extracting text from images and translating it to multiple languages, with authentication, subscription management, and payment processing.

## 🚀 Features

- **OCR Processing**: Extract text from images using Tesseract OCR with GPT-4 Vision fallback
- **Translation**: Translate to 30+ languages with word-level mappings
- **Authentication**: Google and Apple OAuth via Supabase
- **Subscriptions**: Free, Basic ($9.99/mo), and Pro ($19.99/mo) tiers
- **Credit System**: Monthly quotas with bonus credit purchases
- **Payment Processing**: Stripe integration for subscriptions and one-time purchases
- **Cross-Platform**: React Native app for iOS, Android, and Web

## 📁 Project Structure

```
├── backend/                  # FastAPI backend
│   ├── app/
│   │   ├── main.py          # FastAPI application
│   │   ├── auth.py          # JWT authentication
│   │   ├── database.py      # Supabase client
│   │   ├── graph.py         # LangGraph OCR pipeline
│   │   ├── models.py        # Pydantic models
│   │   ├── config.py        # Settings
│   │   ├── routes/          # API routes
│   │   ├── services/        # Business logic
│   │   ├── webhooks/        # Stripe webhooks
│   │   └── utils/           # Utilities
│   ├── supabase/            # Database migrations
│   ├── requirements.txt
│   ├── Dockerfile
│   └── docker-compose.yml
│
└── frontend/                 # React Native (Expo) frontend
    ├── app/                  # Expo Router screens
    │   ├── (auth)/          # Login screens
    │   ├── (tabs)/          # Main app tabs
    │   └── subscription/    # Payment screens
    ├── components/          # UI components
    ├── services/            # API clients
    ├── store/               # Zustand stores
    ├── constants/           # Config & theme
    ├── hooks/               # Custom hooks
    └── types/               # TypeScript types
```

## 🛠️ Setup

### Prerequisites

- Python 3.10+
- Node.js 18+
- Docker (optional, for containerized deployment)
- Supabase account
- Stripe account
- OpenAI API key

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Copy the environment template and configure:
   ```bash
   cp env.example .env
   # Edit .env with your actual values
   ```

4. Run the Supabase migration (see `supabase/README.md`)

5. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Update configuration in `constants/config.ts`:
   - Set `SUPABASE_URL` and `SUPABASE_ANON_KEY`
   - Set `STRIPE_PUBLISHABLE_KEY`
   - Update `API_BASE_URL` if needed

4. Start the development server:
   ```bash
   npm start
   ```

### Docker Deployment

```bash
cd backend
docker-compose up --build
```

## 🔑 Environment Variables

### Backend (.env)

```env
# Required
OPENAI_API_KEY=sk-...
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=eyJ...
SUPABASE_SERVICE_ROLE_KEY=eyJ...
STRIPE_SECRET_KEY=sk_...
STRIPE_WEBHOOK_SECRET=whsec_...

# Stripe Price IDs (create in Stripe Dashboard)
STRIPE_PRICE_BASIC_MONTHLY=price_...
STRIPE_PRICE_PRO_MONTHLY=price_...
STRIPE_PRICE_CREDITS_100=price_...
STRIPE_PRICE_CREDITS_500=price_...

# Optional
FRONTEND_URL=http://localhost:8081
DEBUG=true
```

### Frontend (constants/config.ts)

```typescript
export const SUPABASE_URL = 'https://xxx.supabase.co';
export const SUPABASE_ANON_KEY = 'eyJ...';
export const STRIPE_PUBLISHABLE_KEY = 'pk_...';
```

## 💳 Subscription Tiers

| Tier | Price | Pages/Month | Features |
|------|-------|-------------|----------|
| Free | $0 | 5 | Basic OCR, All languages |
| Basic | $9.99 | 100 | Enhanced OCR, Priority processing |
| Pro | $19.99 | 500 | All features, API access |

### Credit Packs

- **Standard Pack**: 100 pages for $14.99
- **Pro Pack**: 500 pages for $49.99

## 📱 API Endpoints

### Authentication
- `GET /api/auth/me` - Get current user
- `GET /api/auth/stats` - Get user statistics

### OCR Processing
- `POST /api/ocr/process` - Process image (requires auth)

### Subscription
- `GET /api/subscription` - Get current subscription
- `GET /api/subscription/plans` - List available plans
- `POST /api/subscription/checkout` - Create checkout session
- `POST /api/subscription/portal` - Get customer portal URL

### Credits
- `GET /api/credits/balance` - Get credit balance
- `POST /api/credits/purchase` - Purchase credit pack

### Usage
- `GET /api/usage/history` - Get translation history
- `GET /api/usage/stats` - Get usage statistics

## 🔒 Security

- JWT authentication via Supabase
- Row Level Security (RLS) in database
- Service role key used only on backend
- Stripe webhook signature verification
- HTTPS for all API calls

## 🧪 Testing

### Backend
```bash
cd backend
python test_api.py --image test.jpg --language es
```

### Frontend
```bash
cd frontend
npm run typecheck
npm run lint
```

## 📄 License

MIT License - See LICENSE file for details.
