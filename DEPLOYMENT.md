# Deployment Guide for Real Estate Price Prediction API

## Table of Contents
1. [Local Development Setup](#local-development-setup)
2. [Docker Deployment](#docker-deployment)
3. [Cloud Deployment Options](#cloud-deployment-options)
4. [Multi-Core Configuration](#multi-core-configuration)
5. [Production Best Practices](#production-best-practices)

---

## Local Development Setup

### Prerequisites
- Python 3.11 or higher
- pip package manager
- Virtual environment tool (venv)

### Step-by-Step Setup

1. **Create a virtual environment**:
```bash
python -m venv venv
```

2. **Activate the virtual environment**:

   **Windows**:
   ```bash
   venv\Scripts\activate
   ```

   **macOS/Linux**:
   ```bash
   source venv/bin/activate
   ```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Prepare the model** (first time only):
```bash
# Ensure Case Study 1 Data.xlsx is in the current directory
python train_model.py
```

This will generate:
- `xgboost_model.pkl`
- `scaler.pkl`
- `feature_columns.pkl`
- `model_metrics.pkl`

5. **Run the development server**:
```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

6. **Access the API**:
- API: http://localhost:8000
- Interactive Docs: http://localhost:8000/docs
- Alternative Docs: http://localhost:8000/redoc

---

## Docker Deployment

### Prerequisites
- Docker installed and running
- Docker Compose (optional, for advanced setups)

### Build and Run

1. **Build the Docker image**:
```bash
docker build -t real-estate-api:latest .
```

2. **Run the container**:
```bash
docker run -d \
  --name real-estate-api \
  -p 8000:8000 \
  --restart unless-stopped \
  real-estate-api:latest
```

3. **Verify the container is running**:
```bash
docker ps
docker logs real-estate-api
```

4. **Stop the container**:
```bash
docker stop real-estate-api
```

5. **Remove the container**:
```bash
docker rm real-estate-api
```

### Docker Compose (Optional)

Create a `docker-compose.yml`:

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    restart: unless-stopped
    environment:
      - LOG_LEVEL=info
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

Run with:
```bash
docker-compose up -d
```

---

## Cloud Deployment Options

### Option 1: AWS EC2

1. **Launch an EC2 instance**:
   - AMI: Ubuntu 22.04 LTS
   - Instance type: t3.medium (2 vCPUs, 4 GB RAM) or larger
   - Security group: Allow inbound traffic on port 8000

2. **Connect to the instance**:
```bash
ssh -i your-key.pem ubuntu@your-ec2-ip
```

3. **Install Docker**:
```bash
sudo apt update
sudo apt install -y docker.io
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -aG docker ubuntu
```

4. **Deploy the application**:
```bash
# Transfer files or clone repository
git clone <your-repo-url>
cd real-estate-price-prediction

# Build and run
docker build -t real-estate-api .
docker run -d -p 8000:8000 --restart unless-stopped real-estate-api
```

5. **Configure reverse proxy (optional but recommended)**:

Install nginx:
```bash
sudo apt install -y nginx
```

Create nginx configuration (`/etc/nginx/sites-available/api`):
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/api /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Option 2: AWS Elastic Beanstalk

1. **Install EB CLI**:
```bash
pip install awsebcli
```

2. **Initialize EB application**:
```bash
eb init -p docker real-estate-api
```

3. **Create environment and deploy**:
```bash
eb create production-env
eb deploy
```

4. **Access your application**:
```bash
eb open
```

### Option 3: Google Cloud Run

1. **Install Google Cloud SDK**

2. **Build and push to Container Registry**:
```bash
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/real-estate-api

# Or use Artifact Registry
gcloud builds submit --tag us-central1-docker.pkg.dev/YOUR_PROJECT_ID/real-estate/api
```

3. **Deploy to Cloud Run**:
```bash
gcloud run deploy real-estate-api \
  --image gcr.io/YOUR_PROJECT_ID/real-estate-api \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2
```

### Option 4: Azure Container Instances

1. **Login to Azure**:
```bash
az login
```

2. **Create a resource group**:
```bash
az group create --name real-estate-rg --location eastus
```

3. **Create container registry**:
```bash
az acr create --resource-group real-estate-rg \
  --name realestatecr --sku Basic
```

4. **Build and push image**:
```bash
az acr build --registry realestatecr \
  --image real-estate-api:latest .
```

5. **Deploy container**:
```bash
az container create \
  --resource-group real-estate-rg \
  --name real-estate-api \
  --image realestatecr.azurecr.io/real-estate-api:latest \
  --dns-name-label real-estate-api-unique \
  --ports 8000
```

### Option 5: Heroku

1. **Install Heroku CLI**

2. **Create a Procfile**:
```
web: uvicorn app:app --host 0.0.0.0 --port $PORT --workers 4
```

3. **Deploy**:
```bash
heroku login
heroku create real-estate-api
git push heroku main
```

---

## Multi-Core Configuration

### Calculating Optimal Workers

**Formula**: `workers = (2 × CPU cores) + 1`

Examples:
- 2 CPU cores → 5 workers
- 4 CPU cores → 9 workers
- 8 CPU cores → 17 workers

### Setting Workers

**Option 1: Command Line**
```bash
uvicorn app:app --workers 4
```

**Option 2: Docker**
Update `Dockerfile`:
```dockerfile
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "8"]
```

**Option 3: Python Code**
Update `app.py`:
```python
if __name__ == "__main__":
    import multiprocessing
    workers = multiprocessing.cpu_count() * 2 + 1
    uvicorn.run("app:app", host="0.0.0.0", port=8000, workers=workers)
```

### Gunicorn (Alternative to Uvicorn)

For better production performance:

1. **Install Gunicorn**:
```bash
pip install gunicorn
```

2. **Run with Gunicorn**:
```bash
gunicorn app:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120 \
  --access-logfile - \
  --error-logfile -
```

3. **Update Dockerfile**:
```dockerfile
CMD ["gunicorn", "app:app", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

---

## Production Best Practices

### 1. Environment Variables

Create a `.env` file:
```env
API_PORT=8000
API_WORKERS=4
LOG_LEVEL=info
MODEL_PATH=./xgboost_model.pkl
SCALER_PATH=./scaler.pkl
FEATURE_COLUMNS_PATH=./feature_columns.pkl
```

Update `app.py` to use environment variables:
```python
import os
from dotenv import load_dotenv

load_dotenv()

MODEL_PATH = os.getenv('MODEL_PATH', 'xgboost_model.pkl')
```

### 2. Logging Configuration

Add to `app.py`:
```python
import logging
from logging.handlers import RotatingFileHandler

# Configure file logging
handler = RotatingFileHandler('api.log', maxBytes=10000000, backupCount=5)
handler.setFormatter(logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
))
logger.addHandler(handler)
```

### 3. Health Checks

Implement comprehensive health checks:
```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "scaler_loaded": scaler is not None,
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.get("/ready")
async def readiness_check():
    if model is None or scaler is None:
        raise HTTPException(status_code=503, detail="Not ready")
    return {"status": "ready"}
```

### 4. Rate Limiting

Install slowapi:
```bash
pip install slowapi
```

Add to `app.py`:
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/predict")
@limiter.limit("100/minute")
async def predict(request: Request, property_input: PropertyInput):
    # ... existing code
```

### 5. API Key Authentication

```python
from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader

API_KEY = os.getenv("API_KEY", "your-secret-key")
api_key_header = APIKeyHeader(name="X-API-Key")

async def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return api_key

@app.post("/predict")
async def predict(
    property_input: PropertyInput,
    api_key: str = Security(verify_api_key)
):
    # ... existing code
```

### 6. HTTPS/SSL

Using Let's Encrypt with nginx:

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### 7. Monitoring

**Add Prometheus metrics**:

```bash
pip install prometheus-fastapi-instrumentator
```

```python
from prometheus_fastapi_instrumentator import Instrumentator

Instrumentator().instrument(app).expose(app)
```

Access metrics at: http://localhost:8000/metrics

### 8. Database for Prediction History

Add PostgreSQL for storing predictions:

```python
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class Prediction(Base):
    __tablename__ = "predictions"
    id = Column(Integer, primary_key=True)
    location = Column(String)
    size = Column(Float)
    predicted_price = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
```

### 9. Error Tracking

Use Sentry for error tracking:

```bash
pip install sentry-sdk
```

```python
import sentry_sdk

sentry_sdk.init(
    dsn=os.getenv("SENTRY_DSN"),
    traces_sample_rate=1.0,
)
```

### 10. CI/CD Pipeline

Example GitHub Actions workflow (`.github/workflows/deploy.yml`):

```yaml
name: Deploy API

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Build Docker image
        run: docker build -t real-estate-api .
      
      - name: Push to registry
        run: |
          echo ${{ secrets.DOCKER_PASSWORD }} | docker login -u ${{ secrets.DOCKER_USERNAME }} --password-stdin
          docker tag real-estate-api ${{ secrets.DOCKER_USERNAME }}/real-estate-api:latest
          docker push ${{ secrets.DOCKER_USERNAME }}/real-estate-api:latest
      
      - name: Deploy to server
        uses: appleboy/ssh-action@master
        with:
          host: ${{ secrets.SERVER_HOST }}
          username: ${{ secrets.SERVER_USERNAME }}
          key: ${{ secrets.SSH_PRIVATE_KEY }}
          script: |
            docker pull ${{ secrets.DOCKER_USERNAME }}/real-estate-api:latest
            docker stop real-estate-api || true
            docker rm real-estate-api || true
            docker run -d -p 8000:8000 --name real-estate-api ${{ secrets.DOCKER_USERNAME }}/real-estate-api:latest
```

---

## Testing in Production

### Load Testing with Locust

Create `locustfile.py`:

```python
from locust import HttpUser, task, between

class APIUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def predict(self):
        self.client.post("/predict", json={
            "Location": "CityA",
            "Size": 2400.0,
            "Bedrooms": 3.0,
            "Bathrooms": 2.0,
            "Year_Built": 2010,
            "Condition": "Good",
            "Type": "Single Family"
        })
```

Run load test:
```bash
pip install locust
locust -f locustfile.py --host http://localhost:8000
```

### Smoke Testing

```bash
# Health check
curl http://localhost:8000/health

# Single prediction
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"Location":"CityA","Size":2400,"Bedrooms":3,"Bathrooms":2,"Year_Built":2010,"Condition":"Good","Type":"Single Family"}'
```

---

## Troubleshooting

### Common Issues

1. **Port already in use**:
```bash
# Find process using port 8000
lsof -i :8000
# Kill process
kill -9 <PID>
```

2. **Model not loading**:
```bash
# Verify files exist
ls -lh *.pkl
# Retrain model
python train_model.py
```

3. **Out of memory**:
- Reduce number of workers
- Increase instance RAM
- Optimize model size

4. **Slow predictions**:
- Check worker count
- Monitor CPU usage
- Consider caching

---

## Support and Maintenance

### Updating the Model

1. Retrain with new data:
```bash
python train_model.py
```

2. Restart the API:
```bash
# Local
pkill uvicorn
uvicorn app:app --workers 4

# Docker
docker restart real-estate-api
```

### Monitoring Checklist

- [ ] API response times
- [ ] Error rates
- [ ] CPU/Memory usage
- [ ] Request volume
- [ ] Model prediction distribution
- [ ] Database connections (if applicable)

---

## Conclusion

This guide covers the essential steps for deploying the Real Estate Price Prediction API from local development to production environments. Choose the deployment option that best fits your requirements and infrastructure.

For additional support, consult the main README.md or open an issue on GitHub.
