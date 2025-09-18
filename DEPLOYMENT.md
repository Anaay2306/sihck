# 🚀 Deployment Guide - Medicare Telemedicine Portal

This guide provides step-by-step instructions for deploying the Medicare Telemedicine Portal in different environments.

## 📋 Prerequisites

- Python 3.8+
- Node.js 14+
- Git
- PostgreSQL (for production) or SQLite (for development)

## 🔧 Local Development Setup

### 1. Clone and Setup
```bash
git clone https://github.com/Anaay2306/sihck.git
cd sihck
```

### 2. Backend Setup
```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Create environment file
cat > .env << EOF
DATABASE_URL=sqlite:///./rural_telemedicine.db
SECRET_KEY=your-super-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
EOF

# Initialize database
python seed_data.py

# Start backend
python -m uvicorn main:app --reload --port 8000
```

### 3. Frontend Setup
```bash
cd ../frontend

# Install dependencies
npm install

# Create environment file
echo "REACT_APP_API_URL=http://localhost:8000" > .env

# Start frontend
npm start
```

## 🌐 Production Deployment

### Backend (FastAPI)

#### Option 1: Using Gunicorn
```bash
# Install gunicorn
pip install gunicorn

# Run with gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

#### Option 2: Using Docker
```dockerfile
# Dockerfile for backend
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["gunicorn", "main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

### Frontend (React)

#### Build for Production
```bash
cd frontend

# Build production bundle
npm run build

# Serve with nginx or any static server
npx serve -s build -l 3000
```

#### Docker for Frontend
```dockerfile
# Dockerfile for frontend
FROM node:16-alpine as build

WORKDIR /app
COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/build /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

## 🐳 Docker Compose Deployment

Create `docker-compose.yml`:
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:password@db:5432/telemedicine
      - SECRET_KEY=your-production-secret-key
    depends_on:
      - db

  frontend:
    build: ./frontend
    ports:
      - "3000:80"
    depends_on:
      - backend

  db:
    image: postgres:13
    environment:
      - POSTGRES_DB=telemedicine
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

Run with:
```bash
docker-compose up -d
```

## ☁️ Cloud Deployment

### Heroku Deployment

#### Backend (FastAPI)
```bash
# Create Procfile
echo "web: gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:\$PORT" > Procfile

# Create runtime.txt
echo "python-3.9.18" > runtime.txt

# Deploy to Heroku
heroku create your-app-name-backend
heroku addons:create heroku-postgresql:hobby-dev
heroku config:set SECRET_KEY=your-secret-key
git push heroku main
```

#### Frontend (React)
```bash
# Create static.json for React routing
cat > static.json << EOF
{
  "root": "build/",
  "routes": {
    "/**": "index.html"
  }
}
EOF

# Add heroku buildpack
heroku buildpacks:add heroku/nodejs
heroku buildpacks:add https://github.com/heroku/heroku-buildpack-static

# Deploy
git push heroku main
```

### AWS Deployment

#### Backend (EC2 + RDS)
```bash
# On EC2 instance
sudo apt update
sudo apt install python3-pip nginx

# Clone and setup
git clone https://github.com/Anaay2306/sihck.git
cd sihck/backend
pip3 install -r requirements.txt

# Setup systemd service
sudo nano /etc/systemd/system/telemedicine.service
```

Service file content:
```ini
[Unit]
Description=Telemedicine API
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/sihck/backend
ExecStart=/usr/local/bin/gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 127.0.0.1:8000
Restart=always

[Install]
WantedBy=multi-user.target
```

#### Frontend (S3 + CloudFront)
```bash
# Build and upload to S3
npm run build
aws s3 sync build/ s3://your-bucket-name --delete

# Setup CloudFront distribution
aws cloudfront create-distribution --distribution-config file://cloudfront-config.json
```

## 🔒 Security Configuration

### Production Environment Variables
```bash
# Backend .env
DATABASE_URL=postgresql://user:password@host:5432/dbname
SECRET_KEY=your-very-long-and-secure-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# Frontend .env
REACT_APP_API_URL=https://api.yourdomain.com
```

### SSL/HTTPS Setup
```nginx
# Nginx configuration
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl;
    server_name yourdomain.com www.yourdomain.com;
    
    ssl_certificate /path/to/certificate.crt;
    ssl_certificate_key /path/to/private.key;
    
    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    location /api {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 📊 Monitoring & Logging

### Application Monitoring
```python
# Add to main.py
import logging
from fastapi import Request
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    logger.info(f"{request.method} {request.url} - {response.status_code} - {process_time:.2f}s")
    return response
```

### Health Check Endpoints
```python
@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.now()}

@app.get("/ready")
def readiness_check(db: Session = Depends(get_db)):
    try:
        db.execute("SELECT 1")
        return {"status": "ready"}
    except Exception as e:
        raise HTTPException(status_code=503, detail="Database not ready")
```

## 🔄 CI/CD Pipeline

### GitHub Actions Example
```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: 3.9
      - run: pip install -r backend/requirements.txt
      - run: cd backend && python -m pytest

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to Heroku
        uses: akhileshns/heroku-deploy@v3.12.12
        with:
          heroku_api_key: ${{secrets.HEROKU_API_KEY}}
          heroku_app_name: "your-app-name"
          heroku_email: "your-email@example.com"
```

## 📱 Mobile App Deployment

### React Native (Optional)
```bash
# Initialize React Native app
npx react-native init TelemedicineApp
cd TelemedicineApp

# Install dependencies
npm install axios react-navigation

# Build for Android
npx react-native run-android

# Build for iOS
npx react-native run-ios
```

## 🚨 Troubleshooting

### Common Issues
1. **CORS Errors**: Update CORS_ORIGINS in backend
2. **Database Connection**: Check DATABASE_URL format
3. **Port Conflicts**: Ensure ports 8000 and 3000 are available
4. **Build Errors**: Clear node_modules and reinstall

### Performance Optimization
- Enable gzip compression
- Use CDN for static assets
- Implement database connection pooling
- Add Redis for caching
- Use load balancers for high traffic

## 📞 Support

For deployment issues:
- Check logs: `heroku logs --tail` (Heroku)
- Monitor resources: `htop`, `docker stats`
- Database health: Check connection and query performance

---

**Deployment completed successfully! 🎉**
