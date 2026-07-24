# Deployment Guide

## Local Development

### Prerequisites
- Docker & Docker Compose 2.0+ (recommended)
- OR: Python 3.11+, Node.js 20+, MongoDB 7.0+

### Docker Compose (Recommended)

**1. Clone and setup:**
```bash
git clone <repo>
cd ppe-safety-monitoring-system
cp .env.example .env
```

**2. Build and start:**
```bash
docker-compose up --build
```

Services will be running:
- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- Streamlit: http://localhost:8501
- MongoDB: mongodb://localhost:27017

**3. Seed mock data:**
```bash
docker-compose exec backend python ../database/seed_scripts/seed_mock_violations.py
```

**4. Login:**
- Username: `operator`
- Password: `operator123`

### Manual Setup (No Docker)

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env to point to your MongoDB instance
python -m uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev  # Runs on http://localhost:5173
```

**Dashboard:**
```bash
cd dashboard
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py  # Runs on http://localhost:8501
```

**MongoDB:**
```bash
# Using Docker
docker run -d -p 27017:27017 mongo:7.0

# OR using a managed service (MongoDB Atlas)
# Update MONGO_URI in backend/.env
```

---

## Production Deployment

### Pre-Deployment Checklist

- [ ] Change `JWT_SECRET_KEY` to a secure random string (e.g., `openssl rand -hex 32`)
- [ ] Set `DEBUG=false` in backend config
- [ ] Use a production MongoDB instance (MongoDB Atlas, DocumentDB, self-hosted)
- [ ] Configure cloud storage backend (S3, Azure Blob, or GridFS)
- [ ] Set up a reverse proxy (Nginx/HAProxy) with TLS
- [ ] Configure CORS origins to match your domain
- [ ] Set up monitoring (CloudWatch, Datadog, New Relic)
- [ ] Configure alerting for errors and thresholds
- [ ] Set up log aggregation (ELK, Splunk)
- [ ] Test backup/restore procedures
- [ ] Plan capacity and auto-scaling

### Architecture: Single Server

For small deployments (1-5 cameras):

```
Your Server (Ubuntu 20.04+)
├── Nginx (reverse proxy, :80/:443)
├── Docker Compose
│   ├── Backend (FastAPI, :8000 internal)
│   ├── Frontend build artifacts (served via Nginx)
│   ├── Streamlit (:8501 internal, optional)
│   └── MongoDB (or external)
```

**Deployment steps:**

1. **Provision server:**
   ```bash
   # AWS EC2, DigitalOcean, Linode, etc.
   # Ubuntu 20.04+ with 2GB RAM minimum
   sudo apt update && sudo apt upgrade -y
   sudo apt install docker.io docker-compose nginx -y
   ```

2. **Clone and setup:**
   ```bash
   git clone <repo> /opt/ppe-monitoring
   cd /opt/ppe-monitoring
   cp .env.example .env
   # Edit .env with production values
   ```

3. **Build and start:**
   ```bash
   docker-compose -f docker-compose.yml up -d --build
   ```

4. **Configure Nginx:**
   ```nginx
   # /etc/nginx/sites-available/ppe-monitoring
   upstream backend {
     server localhost:8000;
   }
   
   upstream dashboard {
     server localhost:8501;
   }
   
   server {
     listen 80;
     server_name ppe.example.com;
     return 301 https://$server_name$request_uri;  # Redirect to HTTPS
   }
   
   server {
     listen 443 ssl http2;
     server_name ppe.example.com;
     ssl_certificate /etc/letsencrypt/live/ppe.example.com/fullchain.pem;
     ssl_certificate_key /etc/letsencrypt/live/ppe.example.com/privkey.pem;
   
     # Gzip compression
     gzip on;
     gzip_types text/plain text/css application/json application/javascript;
   
     # Frontend SPA
     location / {
       root /opt/ppe-monitoring/frontend/dist;
       try_files $uri $uri/ /index.html;
       expires 1h;
       add_header Cache-Control "public, immutable";
     }
   
     # API proxy
     location /api {
       proxy_pass http://backend;
       proxy_set_header Host $host;
       proxy_set_header X-Real-IP $remote_addr;
       proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
       proxy_set_header X-Forwarded-Proto $scheme;
     }
   
     # WebSocket proxy
     location /ws {
       proxy_pass http://backend;
       proxy_http_version 1.1;
       proxy_set_header Upgrade $http_upgrade;
       proxy_set_header Connection "upgrade";
       proxy_set_header Host $host;
       proxy_read_timeout 86400;
     }
   
     # Static files (violation screenshots)
     location /static {
       alias /opt/ppe-monitoring/storage;
       expires 7d;
     }
   
     # Analytics dashboard (optional)
     location /dashboard {
       proxy_pass http://dashboard;
       proxy_set_header Host $host;
     }
   }
   ```

5. **Enable and start Nginx:**
   ```bash
   sudo ln -s /etc/nginx/sites-available/ppe-monitoring /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

6. **SSL certificate (Let's Encrypt):**
   ```bash
   sudo apt install certbot python3-certbot-nginx -y
   sudo certbot certonly --standalone -d ppe.example.com
   # Auto-renewal via cron
   sudo certbot renew --dry-run
   ```

7. **Seed production data:**
   ```bash
   docker-compose exec backend python ../database/seed_scripts/seed_mock_violations.py
   ```

8. **Monitor logs:**
   ```bash
   docker-compose logs -f backend
   docker-compose logs -f frontend
   ```

### Architecture: Scaled Deployment (Kubernetes)

For high-traffic or multi-region deployments:

**Helm Chart Structure:**
```
helm/ppe-monitoring/
├── Chart.yaml
├── values.yaml
├── templates/
│   ├── backend-deployment.yaml
│   ├── backend-service.yaml
│   ├── frontend-deployment.yaml
│   ├── frontend-service.yaml
│   ├── ingress.yaml
│   └── configmap.yaml
```

**Deploy to Kubernetes:**
```bash
helm install ppe-monitoring ./helm/ppe-monitoring \
  --set image.tag=latest \
  --set mongodb.uri="mongodb+srv://..." \
  --set jwt.secret="<generate random>"
```

**Key considerations:**
- Replicas: 2-3 for backend (stateless)
- Shared session store: Redis for WebSocket connection tracking
- Persistent storage: S3/Azure for violation screenshots
- Database: MongoDB Atlas (managed, automatic scaling)
- CDN: CloudFront/Cloudflare for frontend assets
- Load balancer: AWS ALB / Google Cloud Load Balancer
- Auto-scaling: Based on CPU/memory or request count

---

## Database

### MongoDB Atlas (Cloud)

1. Create cluster at https://cloud.mongodb.com
2. Get connection string: `mongodb+srv://user:password@cluster.mongodb.net/ppe_safety_db`
3. Update `.env`:
   ```
   MONGO_URI=mongodb+srv://user:password@cluster.mongodb.net
   MONGO_DB_NAME=ppe_safety_db
   ```

### Self-Hosted MongoDB

1. Install MongoDB on a dedicated server or use Docker
2. Enable authentication:
   ```javascript
   use admin
   db.createUser({
     user: "ppe_user",
     pwd: passwordPrompt(),
     roles: [{ role: "readWrite", db: "ppe_safety_db" }]
   })
   ```
3. Enable TLS (for production)
4. Configure backups (mongodump daily)

### Database Maintenance

**Backup:**
```bash
mongodump --uri="mongodb://user:pass@host:27017/ppe_safety_db" --out=./backups
```

**Restore:**
```bash
mongorestore --uri="mongodb://user:pass@host:27017" ./backups
```

**Indexes:**
Already created on app startup (`_ensure_indexes()` in `db/mongodb.py`). Verify:
```bash
db.violations.getIndexes()
```

**Retention Policy:**
TTL indexes automatically delete old detections. Configured in `DETECTION_RETENTION_DAYS` (default: 30).

---

## Cloud Storage

### AWS S3

1. Create S3 bucket and IAM user with `s3:PutObject`, `s3:GetObject` permissions
2. Install boto3:
   ```bash
   pip install boto3
   ```
3. Implement `S3StorageService` (template in roadmap)
4. Configure `.env`:
   ```
   STORAGE_BACKEND=s3
   AWS_ACCESS_KEY_ID=...
   AWS_SECRET_ACCESS_KEY=...
   S3_BUCKET=ppe-monitoring-violations
   S3_REGION=us-east-1
   ```

### Azure Blob Storage

1. Create storage account and container
2. Install azure-storage-blob:
   ```bash
   pip install azure-storage-blob
   ```
3. Implement `AzureStorageService`
4. Configure `.env`:
   ```
   STORAGE_BACKEND=azure
   AZURE_STORAGE_CONNECTION_STRING=...
   AZURE_CONTAINER_NAME=violations
   ```

### GridFS (MongoDB)

If all data should stay in MongoDB:

```python
# backend/app/services/storage_service/gridfs_storage.py
from pymongo.errors import NoFile
from gridfs import GridFS

class GridFSStorageService(StorageServiceInterface):
    def __init__(self, db):
        self._fs = GridFS(db)
    
    async def save_image(self, image_bytes, camera_id, violation_id, date_str):
        file_id = self._fs.put(
            image_bytes,
            filename=f"{camera_id}/{date_str}/{violation_id}.jpg"
        )
        return str(file_id)
    
    async def get_image_url(self, stored_reference):
        return f"/api/v1/image/{stored_reference}"
    
    async def delete_image(self, stored_reference):
        try:
            self._fs.delete(ObjectId(stored_reference))
            return True
        except NoFile:
            return False
```

---

## Monitoring & Alerting

### Health Checks

**Backend:**
```bash
curl http://localhost:8000/api/v1/system
```

**Monitoring:**
```bash
# Kubernetes: create a ServiceMonitor for Prometheus
# Docker: check `docker-compose logs`
# Manual: set up a cron job to poll /system every minute
```

### Logging

Structured logs are sent to stdout. Capture with:
- **Docker Compose:** `docker-compose logs`
- **Kubernetes:** `kubectl logs <pod>`
- **ELK Stack:** Filebeat → Elasticsearch → Kibana
- **CloudWatch:** Use AWS CloudWatch agent

### Alerting Rules

**Recommended:**
- `db_status != "healthy"` → Critical alert
- `violation_confidence_threshold` exceeds baseline → Warning
- `detection_source_mode = "offline"` → Critical
- Response time > 1s → Warning
- Error rate > 5% → Warning

---

## Scaling Tips

### Horizontal Scaling

1. **Multiple backend instances:**
   - Use load balancer (Nginx, AWS ALB)
   - All instances point to same MongoDB
   - Session state: keep in Redis (for WS connection tracking)

2. **Database read replicas:**
   ```bash
   # MongoDB Atlas: enable automatic failover
   # Self-hosted: configure replica set
   ```

3. **Frontend CDN:**
   - Upload built assets to CloudFront/Cloudflare
   - Cache ttl: 1 day for versioned bundles

### Performance Optimization

1. **MongoDB:**
   - Index heavily used queries (done at startup)
   - Use projection to limit fields returned
   - TTL indexes for auto-cleanup

2. **Backend:**
   - Cache settings in memory (they change rarely)
   - Use connection pooling (FastAPI handles this)
   - Batch violation inserts if throughput is high

3. **Frontend:**
   - Code splitting via Vite (automatic)
   - Image optimization for violation screenshots
   - React Query caching strategies

---

## Troubleshooting

### Backend won't start
```bash
docker-compose logs backend
# Check: MONGO_URI, JWT_SECRET_KEY, port conflicts
```

### Frontend blank page
```bash
# Clear cache: Ctrl+Shift+Delete
# Check: http://localhost:5173/api/v1/auth/me redirects to login
# Browser console for errors
```

### WebSocket connection fails
```bash
# Ensure backend is running
# Check: CORS origins in settings
# Verify: no reverse proxy blocking /ws
```

### MongoDB connection refused
```bash
# Is MongoDB running? docker ps | grep mongo
# Check: MONGO_URI in .env
# Network: can backend reach MongoDB? docker-compose exec backend ping mongodb
```

---

## CI/CD Pipeline

Example GitHub Actions workflow:

```yaml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with: { python-version: '3.11' }
      - run: pip install -r backend/requirements.txt
      - run: cd backend && python -m pytest tests/

  build-and-push:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: docker/setup-buildx-action@v2
      - run: |
          docker build -t ppe-backend:${{ github.sha }} ./backend
          docker tag ppe-backend:${{ github.sha }} ppe-backend:latest
          # Push to registry (Docker Hub, ECR, etc.)

  deploy:
    needs: build-and-push
    runs-on: ubuntu-latest
    steps:
      - run: |
          ssh user@server.com "cd /opt/ppe-monitoring && git pull && docker-compose up -d"
```

---

## Support & Maintenance

- **Regular backups:** Daily MongoDB dumps to S3
- **Security updates:** Monitor FastAPI, React, MongoDB releases
- **Storage cleanup:** TTL index runs daily for old detections
- **Performance monitoring:** Track response times, error rates
- **Capacity planning:** Monitor storage growth (screenshots accumulate)

---

*Last updated: July 2026*
