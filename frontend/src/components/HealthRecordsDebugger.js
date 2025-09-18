import React, { useState, useEffect, useContext } from 'react';
import { AuthContext } from '../App';
import axios from 'axios';

const HealthRecordsDebugger = () => {
  const { user } = useContext(AuthContext);
  const [debugInfo, setDebugInfo] = useState({});
  const [apiResponse, setApiResponse] = useState(null);
  const [loading, setLoading] = useState(false);

  const runDebugTests = async () => {
    setLoading(true);
    const debug = {
      timestamp: new Date().toISOString(),
      user: user ? { id: user.id, name: user.name, role: user.role } : null,
      token: localStorage.getItem('token') ? 'Present' : 'Missing',
      tests: []
    };

    try {
      // Test 1: Check authentication
      debug.tests.push({
        name: 'Authentication Check',
        status: user ? 'PASS' : 'FAIL',
        details: user ? `Logged in as ${user.name} (${user.role})` : 'No user logged in'
      });

      if (user) {
        // Test 2: API connectivity
        try {
          const response = await axios.get('/records/my-records', {
            headers: {
              'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
          });

          debug.tests.push({
            name: 'API Connectivity',
            status: 'PASS',
            details: `Status: ${response.status}, Records: ${response.data.records?.length || 0}`
          });

          setApiResponse(response.data);

          // Test 3: Data structure validation
          const hasValidStructure = response.data.records && Array.isArray(response.data.records);
          debug.tests.push({
            name: 'Data Structure',
            status: hasValidStructure ? 'PASS' : 'FAIL',
            details: hasValidStructure ? 
              `Valid array with ${response.data.records.length} records` : 
              'Invalid or missing records array'
          });

          // Test 4: Record content validation
          if (response.data.records && response.data.records.length > 0) {
            const sampleRecord = response.data.records[0];
            const hasRequiredFields = sampleRecord.id && sampleRecord.type && sampleRecord.date;
            
            debug.tests.push({
              name: 'Record Content',
              status: hasRequiredFields ? 'PASS' : 'FAIL',
              details: hasRequiredFields ? 
                `Sample record has required fields: ${Object.keys(sampleRecord).join(', ')}` :
                'Sample record missing required fields'
            });
          } else {
            debug.tests.push({
              name: 'Record Content',
              status: 'WARN',
              details: 'No records available to validate'
            });
          }

        } catch (apiError) {
          debug.tests.push({
            name: 'API Connectivity',
            status: 'FAIL',
            details: `Error: ${apiError.response?.status || 'Network'} - ${apiError.message}`
          });

          setApiResponse({ error: apiError.message, status: apiError.response?.status });
        }
      }

    } catch (error) {
      debug.tests.push({
        name: 'Debug Process',
        status: 'FAIL',
        details: `Unexpected error: ${error.message}`
      });
    }

    setDebugInfo(debug);
    setLoading(false);
  };

  const createSampleData = async () => {
    if (!user || user.role !== 'doctor') {
      alert('You need to be logged in as a doctor to create sample data');
      return;
    }

    try {
      setLoading(true);
      
      // Get patient ID (you might need to adjust this based on your system)
      const patientsResponse = await axios.get('/patients/', {
        headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
      });

      if (patientsResponse.data.length === 0) {
        alert('No patients found. Please register a patient first.');
        return;
      }

      const patientId = patientsResponse.data[0].id;
      
      // Get doctor ID
      const doctorsResponse = await axios.get('/doctors/', {
        headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
      });

      const doctor = doctorsResponse.data.find(d => d.user.email === user.email);
      if (!doctor) {
        alert('Doctor profile not found');
        return;
      }

      // Create sample records
      const sampleRecords = [
        {
          patient_id: patientId,
          doctor_id: doctor.id,
          symptoms: "High fever, headache, body aches",
          diagnosis: "Viral fever",
          prescriptions: "Paracetamol 500mg twice daily, rest for 3 days",
          notes: "Patient advised to drink plenty of fluids",
          is_emergency: false
        },
        {
          patient_id: patientId,
          doctor_id: doctor.id,
          symptoms: "Chest pain, difficulty breathing",
          diagnosis: "Acute chest pain - requires investigation",
          prescriptions: "Aspirin 75mg, referred to cardiology",
          notes: "Emergency consultation - patient stable",
          is_emergency: true
        }
      ];

      let created = 0;
      for (const record of sampleRecords) {
        try {
          await axios.post('/records/', record, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
          });
          created++;
        } catch (error) {
          console.error('Failed to create record:', error);
        }
      }

      alert(`Created ${created} sample records`);
      runDebugTests(); // Refresh debug info

    } catch (error) {
      alert(`Failed to create sample data: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ 
      position: 'fixed', 
      top: '10px', 
      right: '10px', 
      width: '400px', 
      background: 'white', 
      border: '2px solid #007bff', 
      borderRadius: '8px', 
      padding: '15px',
      boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
      zIndex: 1000,
      fontSize: '12px'
    }}>
      <h3 style={{ margin: '0 0 10px 0', color: '#007bff' }}>🔧 Health Records Debugger</h3>
      
      <div style={{ marginBottom: '10px' }}>
        <button 
          onClick={runDebugTests} 
          disabled={loading}
          style={{ 
            marginRight: '5px', 
            padding: '5px 10px', 
            backgroundColor: '#007bff', 
            color: 'white', 
            border: 'none', 
            borderRadius: '4px',
            cursor: loading ? 'not-allowed' : 'pointer'
          }}
        >
          {loading ? '⏳ Testing...' : '🔍 Run Debug Tests'}
        </button>
        
        <button 
          onClick={createSampleData} 
          disabled={loading || !user || user.role !== 'doctor'}
          style={{ 
            padding: '5px 10px', 
            backgroundColor: '#28a745', 
            color: 'white', 
            border: 'none', 
            borderRadius: '4px',
            cursor: (loading || !user || user.role !== 'doctor') ? 'not-allowed' : 'pointer'
          }}
        >
          {loading ? '⏳ Creating...' : '📝 Create Sample Data'}
        </button>
      </div>

      {debugInfo.tests && (
        <div>
          <h4 style={{ margin: '10px 0 5px 0' }}>Test Results:</h4>
          {debugInfo.tests.map((test, index) => (
            <div key={index} style={{ 
              marginBottom: '5px', 
              padding: '5px', 
              backgroundColor: test.status === 'PASS' ? '#d4edda' : 
                             test.status === 'WARN' ? '#fff3cd' : '#f8d7da',
              borderRadius: '3px',
              fontSize: '11px'
            }}>
              <strong>{test.status === 'PASS' ? '✅' : test.status === 'WARN' ? '⚠️' : '❌'} {test.name}:</strong>
              <br />
              {test.details}
            </div>
          ))}
        </div>
      )}

      {apiResponse && (
        <div style={{ marginTop: '10px' }}>
          <h4 style={{ margin: '10px 0 5px 0' }}>API Response:</h4>
          <div style={{ 
            backgroundColor: '#f8f9fa', 
            padding: '8px', 
            borderRadius: '4px', 
            maxHeight: '200px', 
            overflow: 'auto',
            fontSize: '10px',
            fontFamily: 'monospace'
          }}>
            <pre>{JSON.stringify(apiResponse, null, 2)}</pre>
          </div>
        </div>
      )}

      <div style={{ marginTop: '10px', fontSize: '10px', color: '#666' }}>
        <strong>Debug Info:</strong><br />
        User: {user ? `${user.name} (${user.role})` : 'Not logged in'}<br />
        Token: {localStorage.getItem('token') ? 'Present' : 'Missing'}<br />
        Time: {debugInfo.timestamp || 'Not run'}
      </div>
    </div>
  );
};

export default HealthRecordsDebugger;
