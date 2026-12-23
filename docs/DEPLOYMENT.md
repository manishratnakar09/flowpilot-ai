# FlowPilot AI — Live Deployment Guide

## 1. Docker Compose (Single-VM / Local)
```bash
cp .env.example .env
# Set JWT_SECRET_KEY and GEMINI_API_KEY in .env
docker compose up -d --build
docker compose logs -f backend
```

## 2. Backend + PostgreSQL on Render (`render.yaml`)
1. Push the repository to GitHub.
2. In Render Dashboard, select **New → Blueprint** and connect the repository.
3. Render automatically provisions:
   - `flowpilot-ai-db` (managed PostgreSQL free tier)
   - `flowpilot-ai-backend` (FastAPI web service on Python)
4. Manually configure secret env vars in Render:
   - `GEMINI_API_KEY`: Your Google AI Studio key
   - `ALLOWED_ORIGINS`: Your Vercel production URL (e.g., `https://flowpilot-ai.vercel.app`)
5. Verify deployment at `https://<your-render-url>/api/v1/health`.

*Note: Free-tier Render web services spin down after inactivity; send a warm-up `/health` ping 2 minutes before live hackathon judging.*

## 3. Frontend on Vercel (`vercel.json`)
1. Import the same GitHub repository into Vercel.
2. Confirm Build Command (`cd frontend && npm install && npm run build`) and Output Directory (`frontend/dist`) match `vercel.json`.
3. Add Environment Variable:
   - `VITE_API_BASE_URL`: `https://<your-render-url>/api/v1`
4. Deploy and update Render's `ALLOWED_ORIGINS` with the final Vercel domain.

## 4. Security Checklist Before Demo / Production
- Rotate `JWT_SECRET_KEY` to a random 48-byte URL-safe string.
- Never commit `.env` or API keys to GitHub.
- Leave `SMTP_ENABLED=false` during public demos unless using a dedicated sandbox inbox.
- Confirm `/api/v1/health` reports `database_connected: true` and `gemini_configured: true`.
