# 🗄️ Mock Database Setup Guide

## Overview

This guide provides comprehensive tools to create a mock database with realistic patients and health records for testing the Rural Health Portal system.

## 📁 Files Created

### **1. `create_mock_health_records.py`** - Complete Mock Database Creator
- **Purpose**: Creates a complete mock database with patients, doctors, and health records
- **Features**: 
  - 5 realistic patients with detailed profiles
  - 3 doctors with different specializations
  - 15-35 health records with realistic medical data
  - 0-10 emergency alerts
  - Automatic login credential generation

### **2. `add_sample_records.py`** - Add Records to Existing Users
- **Purpose**: Adds sample health records to existing patient accounts
- **Features**:
  - Quick mode for common test accounts
  - Custom mode for specific accounts
  - 10 different realistic health record templates

## 🚀 Quick Start

### **Option 1: Create Complete Mock Database (Recommended)**

```bash
# Run the complete mock database creator
python create_mock_health_records.py
```

This will create:
- **5 Patients** with realistic profiles and medical histories
- **3 Doctors** with different specializations
- **15-35 Health Records** with realistic medical data
- **Emergency Alerts** for testing emergency features

### **Option 2: Add Records to Existing Accounts**

```bash
# Add sample records to existing test accounts
python add_sample_records.py
```

Choose:
1. **Quick mode**: Uses common test account combinations
2. **Custom mode**: Specify your own patient and doctor accounts

## 👥 Mock Patients Created

### **Patient Profiles**

| Name | Email | Age | Village | Medical History |
|------|-------|-----|---------|-----------------|
| **Priya Sharma** | priya.sharma@example.com | 28 | Rajpur Village | No significant history, occasional headaches |
| **Rajesh Kumar** | rajesh.kumar@example.com | 45 | Sundarpur Village | Hypertension, family history of diabetes |
| **Meera Devi** | meera.devi@example.com | 35 | Greenfield Village | Previous pregnancy complications, anemia |
| **Suresh Patel** | suresh.patel@example.com | 52 | Riverside Village | Type 2 diabetes, previous heart palpitations |
| **Anita Singh** | anita.singh@example.com | 31 | Hillside Village | Asthma since childhood |

**All patients use password**: `patient123`

### **Patient Details**
- **Realistic Demographics**: Different ages, genders, villages
- **Medical Histories**: Relevant past medical conditions
- **Blood Groups**: A+, O+, B+, AB+, O-
- **Allergies**: None, Penicillin, Shellfish, Aspirin, Dust/Pollen
- **Emergency Contacts**: Provided for each patient

## 👨‍⚕️ Mock Doctors Created

### **Doctor Profiles**

| Name | Email | Specialization | Location | Experience |
|------|-------|----------------|----------|------------|
| **Dr. Amit Verma** | dr.amit.verma@example.com | General Medicine | Rural Health Center - Rajpur | 12 years |
| **Dr. Sunita Gupta** | dr.sunita.gupta@example.com | Pediatrics | Community Health Center - Sundarpur | 8 years |
| **Dr. Ravi Sharma** | dr.ravi.sharma@example.com | Cardiology | District Hospital - Greenfield | 15 years |

**All doctors use password**: `doctor123`

## 🏥 Health Records Created

### **Record Types**

#### **Common Conditions (70%)**
- **Viral Fever**: High fever, headache, body aches
- **Respiratory Infections**: Cough, sore throat, chest discomfort
- **Gastritis**: Stomach pain, nausea, loss of appetite
- **Hypertension**: High blood pressure, headache, dizziness
- **Diabetes**: Increased thirst, frequent urination, fatigue
- **Arthritis**: Joint pain, morning stiffness, swelling
- **Asthma**: Difficulty breathing, wheezing, chest tightness
- **Migraine**: Severe headache, nausea, light sensitivity

#### **Emergency Cases (20%)**
- **Cardiac Events**: Chest pain, shortness of breath, sweating
- **Acute Conditions**: Severe symptoms requiring immediate attention

#### **Routine Checkups (10%)**
- **Annual Health Assessments**: Preventive care, general health evaluation

### **Record Details**
Each health record includes:
- **Realistic Symptoms**: Detailed symptom descriptions
- **Proper Diagnoses**: Medical diagnoses based on symptoms
- **Prescriptions**: Appropriate medications with dosages
- **Doctor Notes**: Clinical observations and advice
- **Emergency Flags**: Marked for urgent cases
- **Dates**: Random dates within the past year

## 🚨 Emergency Alerts Created

### **Emergency Types**
- **Cardiac**: Heart-related emergencies
- **Respiratory**: Breathing difficulties, asthma attacks
- **Neurological**: Stroke symptoms, severe headaches
- **Trauma**: Accidents, injuries
- **Allergic Reactions**: Severe allergic responses

### **Emergency Details**
- **Location Information**: Specific locations (home, workplace, road)
- **Detailed Descriptions**: Realistic emergency scenarios
- **Status Tracking**: Active, assigned, resolved states

## 🔧 Usage Instructions

### **Step 1: Ensure Backend is Running**
```bash
# Make sure your FastAPI backend is running on http://localhost:8000
# Check by visiting http://localhost:8000/docs
```

### **Step 2: Create Mock Database**
```bash
python create_mock_health_records.py
```

**Expected Output:**
```
[10:30:15] INFO: Testing backend connection...
[10:30:15] INFO: ✅ Backend is accessible
[10:30:16] INFO: Registering mock patients...
[10:30:17] INFO: ✅ Registered patient: Priya Sharma
[10:30:18] INFO: ✅ Registered patient: Rajesh Kumar
...
[10:30:25] INFO: Creating health records...
[10:30:26] INFO: ✅ Created record for Priya Sharma: Viral fever
...
[10:30:35] INFO: ✅ Created 28 health records
[10:30:36] INFO: ✅ Created 7 emergency alerts
[10:30:37] INFO: ✅ Mock Database Creation Complete!
```

### **Step 3: Test the System**

#### **Login as Patient**
1. Go to the frontend application
2. Login with any patient email (e.g., `priya.sharma@example.com`)
3. Password: `patient123`
4. Navigate to Health Records tab
5. View your medical history with realistic data

#### **Login as Doctor**
1. Login with any doctor email (e.g., `dr.amit.verma@example.com`)
2. Password: `doctor123`
3. Navigate to Health Records or Doctor Dashboard
4. View records you've created for patients

## 🧪 Testing Scenarios

### **Patient View Testing**
- **View All Records**: See complete medical history
- **Filter by Type**: Consultation vs Emergency records
- **Search Records**: Search by symptoms, diagnosis, or notes
- **Filter by Doctor**: See records from specific doctors
- **Date Range Filtering**: Filter records by date range
- **Export Records**: Test PDF, CSV, JSON export functionality

### **Doctor View Testing**
- **View Created Records**: See records you've created
- **Patient Information**: View patient names and details
- **Create New Records**: Add new health records
- **Emergency Management**: Handle emergency alerts

### **System Features Testing**
- **Authentication**: Test login/logout functionality
- **Role-Based Access**: Verify patient vs doctor views
- **Real-time Updates**: Test live data updates
- **Offline Storage**: Test offline functionality
- **Error Handling**: Test with invalid data or network issues

## 📊 Data Statistics

### **Generated Data Volume**
- **Patients**: 5 realistic profiles
- **Doctors**: 3 with different specializations
- **Health Records**: 15-35 per database creation
- **Emergency Alerts**: 0-10 per database creation
- **Total Data Points**: 100+ realistic medical data entries

### **Data Quality**
- **Realistic Medical Conditions**: Based on common rural health issues
- **Proper Medical Terminology**: Accurate symptoms and diagnoses
- **Appropriate Prescriptions**: Realistic medication recommendations
- **Clinical Notes**: Professional medical observations
- **Emergency Scenarios**: Realistic emergency situations

## 🔍 Troubleshooting

### **Common Issues**

#### **Backend Connection Failed**
```
❌ Cannot connect to backend. Is it running on http://localhost:8000?
```
**Solution**: Start your FastAPI backend server

#### **Registration Failed**
```
⚠️ Patient registration failed: 400
```
**Solution**: User might already exist, or check backend logs for validation errors

#### **No Records Created**
```
❌ Failed to create record: 401
```
**Solution**: Authentication issue, check if login tokens are valid

### **Debug Mode**
Run with verbose logging:
```bash
python create_mock_health_records.py --verbose
```

## 🎯 Expected Results

### **Before Mock Data**
- ❌ Empty health records page
- ❌ "No records found" message
- ❌ No test data for development

### **After Mock Data**
- ✅ Rich health records with realistic medical data
- ✅ Multiple patients with different medical histories
- ✅ Various doctors with different specializations
- ✅ Emergency alerts for testing emergency features
- ✅ Complete data for testing all system features

## 🔐 Login Credentials Summary

### **Patients**
```
priya.sharma@example.com / patient123
rajesh.kumar@example.com / patient123
meera.devi@example.com / patient123
suresh.patel@example.com / patient123
anita.singh@example.com / patient123
```

### **Doctors**
```
dr.amit.verma@example.com / doctor123
dr.sunita.gupta@example.com / doctor123
dr.ravi.sharma@example.com / doctor123
```

## 🎉 Success Metrics

After running the mock database creation:
- ✅ **5 Patients** with realistic profiles and medical histories
- ✅ **3 Doctors** with different specializations and experience levels
- ✅ **15-35 Health Records** with realistic medical conditions and treatments
- ✅ **Emergency Alerts** for testing emergency management features
- ✅ **Complete Test Environment** ready for comprehensive system testing

The mock database provides a realistic testing environment that closely mimics real-world usage of the Rural Health Portal system.
