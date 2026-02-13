# AI Calling Agent

AI-powered outbound calling system for real estate lead qualification with Hindi + English support.

## Features

- **AI Voice Calling**: Natural female Indian voice using Faster-Whisper (STT) + AI4Bharat (TTS)
- **Hybrid Model**: AI qualifies leads, transfers interested ones to human agents
- **Lead Management**: Import, track, and manage leads with full history
- **Campaign Management**: Schedule calls, configure scripts, set retry logic
- **Real-time Analytics**: Call volume, conversion rates, peak hours analysis
- **Agent Console**: Browser-based interface for human agents to receive transfers
- **Warm Transfer**: Seamless handoff with conversation context and transcript

## Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL 16
- **Cache**: Redis 7
- **Task Queue**: Celery
- **Telephony**: Plivo

### Voice AI
- **STT**: Faster-Whisper (large-v3) - Hindi + English
- **TTS**: AI4Bharat Indic-Parler-TTS - Female Indian voice
- **LLM**: Llama 3.3 70B (or GPT-4)

### Frontend
- **Framework**: Next.js 14 (App Router)
- **UI**: Tailwind CSS + shadcn/ui
- **State**: Zustand + TanStack Query
- **Real-time**: Socket.io + WebRTC

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 20+
- Python 3.11+
- Plivo Account

### 1. Clone and Configure

```bash
cd "calling agent"

# Copy environment file
cp backend/.env.example backend/.env

# Edit .env with your credentials
# - PLIVO_AUTH_ID
# - PLIVO_AUTH_TOKEN
# - PLIVO_PHONE_NUMBER
```

### 2. Start with Docker

```bash
docker-compose up -d
```

This starts:
- Backend API: http://localhost:8000
- Frontend: http://localhost:3000
- PostgreSQL: localhost:5432
- Redis: localhost:6379
- MinIO: http://localhost:9001

### 3. Manual Setup (Development)

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## Project Structure

```
calling-agent/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry
│   │   ├── config.py            # Configuration
│   │   ├── routers/             # API endpoints
│   │   ├── services/            # Business logic
│   │   ├── models/              # Database models
│   │   └── schemas/             # Pydantic schemas
│   └── requirements.txt
├── frontend/
│   ├── app/                     # Next.js pages
│   ├── components/              # React components
│   ├── hooks/                   # Custom hooks
│   └── lib/                     # Utilities
└── docker-compose.yml
```

## API Endpoints

### Leads
- `GET /api/leads` - List leads
- `POST /api/leads` - Create lead
- `POST /api/leads/import` - Bulk import
- `GET /api/leads/{id}` - Get lead
- `PUT /api/leads/{id}` - Update lead
- `DELETE /api/leads/{id}` - Delete lead

### Campaigns
- `GET /api/campaigns` - List campaigns
- `POST /api/campaigns` - Create campaign
- `POST /api/campaigns/{id}/start` - Start campaign
- `POST /api/campaigns/{id}/pause` - Pause campaign

### Calls
- `GET /api/calls` - List calls
- `GET /api/calls/{id}` - Get call details
- `GET /api/calls/{id}/recording` - Get recording
- `GET /api/calls/{id}/transcript` - Get transcript

### Analytics
- `GET /api/analytics/overview` - Dashboard metrics
- `GET /api/analytics/calls` - Call volume
- `GET /api/analytics/conversions` - Funnel data
- `GET /api/analytics/peak-hours` - Peak hours

## Configuration

### Plivo Setup

1. Create account at https://console.plivo.com
2. Get Auth ID and Token from dashboard
3. Buy an Indian phone number
4. Configure webhook URLs in Plivo console:
   - Answer URL: `https://your-domain/api/webhooks/plivo/answer`
   - Hangup URL: `https://your-domain/api/webhooks/plivo/hangup`

### Voice AI Setup

For production deployment:

1. **GPU Server**: RunPod A100 or similar
2. **Models to download**:
   - Faster-Whisper large-v3
   - AI4Bharat Indic-Parler-TTS
   - Llama 3.3 70B (quantized)

## Cost Estimation

| Item | Monthly Cost |
|------|-------------|
| GPU Server (RunPod A100) | ₹50,000 |
| Plivo Telephony (180K calls) | ₹67,000 |
| API Server + Database | ₹10,000 |
| Storage | ₹2,000 |
| **Total** | **₹1,29,000** |

**Cost per minute**: ~₹1.40/min

## License

Proprietary - Green BackMedia

## Contact

- **Company**: Green BackMedia
- **Phone**: +91 8076 350 326
- **Contact**: Himanshu
