# BhashaIQ Deployment Guide

Complete guide for deploying BhashaIQ to production environments.

---

## Deployment Options

### Option 1: Docker Compose (Recommended for Local/VPS)

**Requirements:**
- Docker 20.10+
- Docker Compose 2.0+
- 4GB RAM minimum
- OpenAI API key

**Steps:**

1. **Clone repository:**
```bash
git clone https://github.com/tusharpawar1217/BhashaIQ.git
cd BhashaIQ
```

2. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your OPENAI_API_KEY
```

3. **Start services:**
```bash
docker-compose up -d
```

This will:
- Start PostgreSQL with pgvector
- Run database migrations
- Start BhashaIQ API on port 8000

4. **Verify deployment:**
```bash
curl http://localhost:8000/health
```

5. **Upload documents:**
```bash
docker-compose exec api python scripts/test_upload.py
```

---

### Option 2: Free Tier Cloud Deployment

**Architecture:**
- **Backend**: Render (Free tier)
- **Database**: Supabase (Free tier)
- **Total Cost**: $0/month

#### Step 1: Setup Supabase Database

1. Go to https://supabase.com
2. Create new project
3. Wait for database provisioning (~2 minutes)
4. Go to **Settings → Database → Connection String**
5. Copy the **URI** (not connection pooling)
6. Run in SQL Editor:
```sql
CREATE EXTENSION vector;
```

#### Step 2: Deploy to Render

1. Go to https://render.com
2. Click **New → Web Service**
3. Connect your GitHub repository
4. Configure:
   - **Name**: bhashaiq
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `sh -c "alembic upgrade head && uvicorn src.main:app --host 0.0.0.0 --port $PORT"`
   
5. Add environment variables:
   - `DATABASE_URL`: Your Supabase connection string
   - `OPENAI_API_KEY`: Your OpenAI key
   - `LOG_LEVEL`: INFO

6. Click **Create Web Service**
7. Wait for deployment (~5 minutes)

8. Test:
```bash
curl https://your-app.onrender.com/health
```

---

### Option 3: Railway (Alternative Free Tier)

1. Go to https://railway.app
2. Click **New Project → Deploy from GitHub**
3. Select BhashaIQ repository
4. Add PostgreSQL service
5. Configure environment variables
6. Deploy

Railway automatically:
- Installs dependencies
- Runs migrations
- Provisions database with pgvector
- Provides HTTPS domain

---

### Option 4: VPS Deployment (DigitalOcean, Linode, etc.)

**Requirements:**
- Ubuntu 22.04 LTS
- 2GB RAM minimum
- Root access

**Setup:**

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo apt install docker-compose -y

# Clone repository
git clone https://github.com/tusharpawar1217/BhashaIQ.git
cd BhashaIQ

# Configure environment
cp .env.example .env
nano .env  # Add your OPENAI_API_KEY

# Start services
sudo docker-compose up -d

# Check logs
sudo docker-compose logs -f api
```

**Setup Nginx reverse proxy:**

```bash
sudo apt install nginx -y

sudo tee /etc/nginx/sites-available/bhashaiq <<EOF
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
    }
}
EOF

sudo ln -s /etc/nginx/sites-available/bhashaiq /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

**Setup SSL with Let's Encrypt:**

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

---

## Configuration

### Environment Variables

**Required:**
```env
DATABASE_URL=postgresql://user:pass@host:5432/dbname
OPENAI_API_KEY=sk-...
```

**Optional:**
```env
LOG_LEVEL=INFO
MAX_UPLOAD_SIZE_MB=100
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_RETRIEVAL=5
RERANK_TOP_K=3
MAX_RETRY_ATTEMPTS=2
```

### Database Migrations

**Run migrations:**
```bash
alembic upgrade head
```

**Create new migration:**
```bash
alembic revision --autogenerate -m "description"
```

**Rollback:**
```bash
alembic downgrade -1
```

---

## Monitoring & Logging

### Health Checks

**Endpoints:**
- `/health` - Basic health check
- `/api/v1/health` - Detailed health check

**Docker health check:**
```bash
docker-compose ps  # Check service status
```

### Logs

**View logs:**
```bash
# Docker Compose
docker-compose logs -f api

# Docker standalone
docker logs -f bhashaiq_api

# System logs (VPS)
journalctl -u bhashaiq -f
```

**Log structure:**
```json
{
  "timestamp": "2026-12-02T22:00:00Z",
  "level": "INFO",
  "event": "query_completed",
  "request_id": "abc123",
  "latency_ms": 1850,
  "status": "verified"
}
```

---

## Performance Optimization

### Database Optimization

**Create additional indexes:**
```sql
-- Index for published_date queries
CREATE INDEX idx_documents_published_date ON documents(published_date);

-- Index for department filtering
CREATE INDEX idx_documents_department ON documents(department);

-- Composite index for language + source_type
CREATE INDEX idx_documents_lang_source ON documents(language, source_type);
```

**Tune pgvector index:**
```sql
-- Adjust lists parameter based on data size
-- lists = rows / 1000 (rule of thumb)
CREATE INDEX document_chunks_embedding_idx 
ON document_chunks 
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 500);  -- For ~500,000 chunks
```

### Application Optimization

**Use connection pooling:**
```python
# In database/connection.py
engine = create_engine(
    settings.database_url,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True
)
```

**Cache embedding model:**
```python
# Model loaded once and cached
get_embedding_model()  # Returns cached instance
```

---

## Security Best Practices

### API Security

1. **Enable CORS properly:**
```python
# In src/main.py
allow_origins=["https://yourdomain.com"]  # Not "*"
```

2. **Add rate limiting:**
```bash
pip install slowapi
```

3. **Use HTTPS only:**
```python
# Force HTTPS redirect
from starlette.middleware.httpsredirect import HTTPSRedirectMiddleware
app.add_middleware(HTTPSRedirectMiddleware)
```

### Database Security

1. **Use strong passwords:**
```bash
openssl rand -base64 32  # Generate secure password
```

2. **Restrict database access:**
```sql
-- Allow only application user
REVOKE ALL ON DATABASE bhashaiq FROM PUBLIC;
GRANT CONNECT ON DATABASE bhashaiq TO bhashaiq_user;
```

3. **Enable SSL for database connections:**
```env
DATABASE_URL=postgresql://user:pass@host:5432/db?sslmode=require
```

---

## Scaling

### Horizontal Scaling

**Run multiple API instances:**
```yaml
# docker-compose.yml
services:
  api:
    deploy:
      replicas: 3
```

**Use load balancer:**
```bash
# Nginx upstream
upstream bhashaiq_backend {
    server api1:8000;
    server api2:8000;
    server api3:8000;
}
```

### Vertical Scaling

**Increase resources:**
- **2GB RAM**: 10-20 concurrent users
- **4GB RAM**: 50-100 concurrent users
- **8GB RAM**: 200+ concurrent users

---

## Backup & Recovery

### Database Backup

**Automated backup script:**
```bash
#!/bin/bash
# backup.sh
BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump $DATABASE_URL > "$BACKUP_DIR/bhashaiq_$DATE.sql"
```

**Setup cron:**
```bash
# Daily backup at 2 AM
0 2 * * * /path/to/backup.sh
```

### Disaster Recovery

**Restore from backup:**
```bash
psql $DATABASE_URL < backup_file.sql
```

---

## Troubleshooting

### Common Issues

**Issue: Container won't start**
```bash
# Check logs
docker-compose logs api

# Check if port is in use
lsof -i :8000

# Rebuild container
docker-compose build --no-cache api
```

**Issue: Database connection fails**
```bash
# Test connection
psql $DATABASE_URL

# Check if pgvector is enabled
psql $DATABASE_URL -c "SELECT * FROM pg_extension WHERE extname='vector'"
```

**Issue: Out of memory**
```bash
# Check memory usage
docker stats

# Increase Docker memory limit
# Docker Desktop → Settings → Resources → Memory
```

---

## Cost Estimation

### Free Tier Limits

**Render:**
- 750 hours/month (always-on with one app)
- Sleeps after 15 min inactivity
- 512MB RAM

**Supabase:**
- 500MB database
- 2GB bandwidth/month
- Unlimited API requests

**OpenAI:**
- Pay per token
- GPT-4o-mini: $0.15/1M input, $0.60/1M output
- ~$0.01 per query (estimate)

**Estimated Monthly Cost:**
- 100 queries/day: ~$30/month
- 1000 queries/day: ~$300/month

---

## Production Checklist

Before going live:

- [ ] Database migrations applied
- [ ] Environment variables configured
- [ ] API key rotation setup
- [ ] HTTPS enabled
- [ ] CORS configured properly
- [ ] Rate limiting enabled
- [ ] Logging configured
- [ ] Health checks working
- [ ] Backup system setup
- [ ] Monitoring dashboard
- [ ] Error alerting configured
- [ ] Documentation updated

---

## Support

For deployment issues:
- Check [GitHub Issues](https://github.com/tusharpawar1217/BhashaIQ/issues)
- Review logs (`docker-compose logs -f`)
- Test locally first (`docker-compose up`)

---

**Deployment Status**: Ready for production ✅
