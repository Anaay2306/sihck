# 🚀 How to Run Mock Health Records - Step by Step

## Current Issues Found:
1. ✅ **Records router added** to main.py (fixed)
2. ❌ **Backend dependencies missing** (need to install)
3. ❌ **Backend not running** (need to start)

## Step-by-Step Instructions:

### **Step 1: Install Missing Dependencies**
```bash
# Navigate to project root
cd c:\Users\devv\OneDrive\Desktop\sihdih\sihdih

# Activate virtual environment (if not already active)
.venv\Scripts\activate

# Install required packages
pip install python-jose[cryptography] passlib[bcrypt] python-multipart
```

### **Step 2: Start Backend Server**
```bash
# Navigate to backend directory
cd backend

# Start the server
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [XXXX] using StatReload
INFO:     Started server process [XXXX]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### **Step 3: Test Backend is Working**
Open browser and go to: http://127.0.0.1:8000/docs

You should see the FastAPI documentation page.

### **Step 4: Run Mock Data Script**
```bash
# Open NEW terminal/command prompt
# Navigate to project root (NOT backend folder)
cd c:\Users\devv\OneDrive\Desktop\sihdih\sihdih

# Activate virtual environment
.venv\Scripts\activate

# Run the mock data script
python create_mock_health_records.py
```

**Expected Output:**
```
Mock Health Records Database Creator
====================================
[01:15:30] INFO: Testing backend connection...
[01:15:30] INFO: ✅ Backend is accessible
[01:15:31] INFO: Registering mock patients...
[01:15:32] INFO: ✅ Registered patient: Priya Sharma
[01:15:33] INFO: ✅ Registered patient: Rajesh Kumar
...
[01:15:45] INFO: ✅ Created 28 health records
[01:15:46] INFO: ✅ Mock Database Creation Complete!
```

### **Step 5: Test in Frontend**
1. **Start Frontend** (if not already running):
   ```bash
   cd frontend
   npm start
   ```

2. **Login with Mock Accounts**:
   - **Patient**: `priya.sharma@example.com` / `patient123`
   - **Doctor**: `dr.amit.verma@example.com` / `doctor123`

3. **View Health Records**:
   - Go to Health Records tab
   - You should see realistic medical records with real data

## 🔧 Alternative: Quick Test Method

If the full script doesn't work, try this simple test:

### **Step A: Test API Endpoint**
```bash
# Test if records endpoint works
curl http://127.0.0.1:8000/records/my-records
```

### **Step B: Manual Account Creation**
1. Go to http://127.0.0.1:8000/docs
2. Use the `/auth/register/patient` endpoint to create a patient
3. Use the `/auth/register/doctor` endpoint to create a doctor
4. Use the `/records/` endpoint to create health records

### **Step C: Simple Test Script**
```bash
python quick_add_records.py
```

## 🎯 Expected Results

After successful setup:
- ✅ Backend running on http://127.0.0.1:8000
- ✅ 5 mock patients created
- ✅ 3 mock doctors created  
- ✅ 15-35 health records with realistic medical data
- ✅ Frontend shows real health records (no more empty states)

## 🔍 Troubleshooting

### **Backend Won't Start**
```bash
# Install all dependencies
pip install fastapi uvicorn sqlalchemy python-jose[cryptography] passlib[bcrypt] python-multipart requests
```

### **404 Error on /records/my-records**
- Check that `records.router` is included in main.py (already fixed)
- Restart backend server

### **Mock Script Connection Error**
- Make sure backend is running on http://127.0.0.1:8000
- Check firewall/antivirus isn't blocking the connection

### **No Records Showing in Frontend**
- Check browser console for errors
- Verify authentication token is present
- Test API endpoint directly in browser/Postman

## 📞 Quick Commands Summary

```bash
# Terminal 1: Start Backend
cd c:\Users\devv\OneDrive\Desktop\sihdih\sihdih\backend
uvicorn main:app --reload --host 127.0.0.1 --port 8000

# Terminal 2: Create Mock Data
cd c:\Users\devv\OneDrive\Desktop\sihdih\sihdih
python create_mock_health_records.py

# Terminal 3: Start Frontend (if needed)
cd c:\Users\devv\OneDrive\Desktop\sihdih\sihdih\frontend
npm start
```

Follow these steps in order and you should have a working system with realistic health records data!
