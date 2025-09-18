# 🏥 Medicare Telemedicine Portal - SIHCK

A comprehensive full-stack telemedicine platform designed for rural healthcare accessibility, featuring role-based authentication, real-time consultations, AI-powered symptom analysis, and emergency response systems.

## 🌟 Project Overview

This Medicare Telemedicine Portal was developed as part of the Smart India Hackathon (SIHCK) to address healthcare challenges in rural areas. The platform connects patients with healthcare professionals through a secure, feature-rich web application.

## 🚀 Key Features

### 🔐 **Multi-Role Authentication System**
- **Patients**: Register, book consultations, manage health records
- **Doctors**: Manage consultations, view patient records, handle emergencies
- **Admins**: System oversight, user management, analytics dashboard
- **Government Officials**: Population health insights, outbreak monitoring

### 💊 **Core Healthcare Features**
- **Video Consultations**: Queue-based consultation system
- **Health Records Management**: Offline-capable medical records with search
- **AI Symptom Analysis**: Advanced AI-powered symptom checker with risk assessment
- **Emergency Services**: Real-time emergency alert system with doctor assignment
- **Pharmacy Management**: Medicine inventory tracking with stock alerts
- **Government Analytics**: Population health insights and outbreak tracking

### 🛠️ **Technical Features**
- **Real-time Dashboard**: Live statistics and system monitoring
- **Offline Support**: IndexedDB caching for critical data
- **Responsive Design**: Mobile-first UI design
- **Multilingual Support**: i18n implementation ready
- **Security**: JWT-based authentication with role-based access control

## 📋 Tech Stack

### Backend
- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: ORM for database operations
- **PostgreSQL/SQLite**: Database systems
- **JWT**: Secure authentication tokens
- **Pydantic**: Data validation and serialization
- **Uvicorn**: ASGI server

### Frontend
- **React 18**: Modern UI framework
- **React Router**: Client-side routing
- **Axios**: HTTP client for API communication
- **Dexie**: IndexedDB wrapper for offline support
- **i18next**: Internationalization framework

## 🔧 Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js 14+
- Git

### 1. Clone the Repository
```bash
git clone https://github.com/Anaay2306/sihck.git
cd sihck
```

### 2. Backend Setup
```bash
cd backend
pip install -r requirements.txt

# Create environment file
echo "DATABASE_URL=sqlite:///./rural_telemedicine.db
SECRET_KEY=your-secret-key-here-make-it-long-and-secure
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30" > .env

# Initialize database and seed data
python seed_data.py

# Start backend server
python -m uvicorn main:app --reload --port 8000
```

### 3. Frontend Setup
```bash
cd frontend
npm install

# Create environment file
echo "REACT_APP_API_URL=http://localhost:8000" > .env

# Start frontend development server
npm start
```

## 👥 Login Credentials

### Admin Access
- **Email**: `admin@ruralhealth.gov.in`
- **Password**: `admin123`
- **Access Codes**: `RURAL_HEALTH_2024`, `GOV_HEALTH_ADMIN`, `EMERGENCY_OVERRIDE`

### Sample Users
- **Government**: `rajesh.kumar@health.gov.in` / `gov123`
- **Doctor**: `dr.amit.verma@example.com` / `doctor123`
- **Patient**: `priya.sharma@example.com` / `patient123`

## 🏗️ Project Structure

```
sihck/
├── backend/
│   ├── routes/              # API endpoints
│   │   ├── auth.py         # Authentication
│   │   ├── admin_routes.py # Admin dashboard
│   │   ├── doctors.py      # Doctor management
│   │   ├── patients.py     # Patient management
│   │   ├── emergency.py    # Emergency services
│   │   └── ai_routes.py    # AI symptom analysis
│   ├── models.py           # Database models
│   ├── schemas.py          # Pydantic schemas
│   ├── database.py         # Database configuration
│   ├── utils.py            # Utility functions
│   ├── main.py             # FastAPI application
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/     # Reusable components
│   │   ├── pages/          # Page components
│   │   ├── utils/          # Utility functions
│   │   └── App.js          # Main application
│   ├── public/
│   └── package.json        # Node dependencies
└── README.md
```

## 🔗 API Endpoints

### Authentication
- `POST /auth/register` - Basic user registration
- `POST /auth/register/patient` - Patient registration with medical info
- `POST /auth/register/doctor` - Doctor registration with credentials
- `POST /auth/login` - User login
- `POST /auth/admin-login` - Admin login with access codes

### Admin Dashboard
- `GET /admin/dashboard/stats` - Real-time system statistics
- `GET /admin/dashboard/doctors` - Doctor status information
- `GET /admin/dashboard/consultations` - Consultation analytics

### Healthcare Services
- `GET /doctors` - List available doctors
- `POST /queues/join` - Join consultation queue
- `POST /emergency/alerts` - Create emergency alert
- `POST /ai-symptom-checker/analyze` - AI symptom analysis

## 🎯 Key Achievements

### ✅ **Registration System**
- Fixed all role-based registration endpoints
- Comprehensive validation and error handling
- Support for nested user objects (patient/doctor specific data)

### ✅ **Admin Dashboard**
- Real-time statistics display
- Live data fetching every 30 seconds
- Emergency case monitoring
- Recent activities feed

### ✅ **Database Management**
- Proper enum handling for user roles and queue status
- Sample data population scripts
- Database migration support

### ✅ **Testing & Debugging**
- Comprehensive test scripts for all endpoints
- Registration debugging tools
- Frontend test forms for validation

## 🚀 Deployment

### Backend Deployment
```bash
# Production server
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Frontend Deployment
```bash
# Build for production
npm run build

# Serve static files
npx serve -s build -l 3000
```

## 🔒 Security Features

- **JWT Authentication**: Secure token-based authentication
- **Role-based Access Control**: Endpoint protection by user role
- **Password Hashing**: Bcrypt encryption
- **Input Validation**: Pydantic schema validation
- **Admin Access Codes**: Additional security layer for admin registration

## 📱 Mobile Support

- Responsive design works on all device sizes
- Progressive Web App (PWA) ready
- Offline functionality for critical features
- Touch-friendly interface

## 🌐 Internationalization

- i18next integration for multi-language support
- Language detection and switching
- Ready for Hindi, English, and regional languages

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Smart India Hackathon (SIHCK) organizers
- Healthcare workers in rural areas
- Open source community
- Government health initiatives

## 📞 Support

For support and questions:
- **GitHub Issues**: [Create an issue](https://github.com/Anaay2306/sihck/issues)
- **Email**: support@ruraltelemedicine.com
- **Emergency Helpline**: 108

---

**Built with ❤️ for rural healthcare accessibility**

### 🏆 Smart India Hackathon - SIHCK Project
**Team**: Rural Healthcare Innovation  
**Category**: Healthcare Technology  
**Year**: 2025
