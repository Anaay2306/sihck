import React, { useState, useEffect, useContext } from 'react';
import { useTranslation } from 'react-i18next';
import { AuthContext } from '../App';
import PatientHistoryTab from '../components/PatientHistoryTab';
import DoctorAvailabilityStatus from '../components/DoctorAvailabilityStatus';
import LoadingSpinner from '../components/LoadingSpinner';
import InteractiveCard from '../components/InteractiveCard';
import axios from 'axios';

const DoctorDashboard = () => {
  const { user } = useContext(AuthContext);
  const { t } = useTranslation();
  const [dashboardData, setDashboardData] = useState({});
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('queue');
  const [doctorInfo, setDoctorInfo] = useState(null);
  const [liveEmergencyAlerts, setLiveEmergencyAlerts] = useState([]);

  useEffect(() => {
    fetchDashboardData();
    fetchLiveEmergencyAlerts();
    
    // Set up real-time polling for emergency alerts
    const emergencyInterval = setInterval(fetchLiveEmergencyAlerts, 15000); // Every 15 seconds
    
    return () => {
      clearInterval(emergencyInterval);
    };
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const fetchLiveEmergencyAlerts = async () => {
    try {
      const token = localStorage.getItem('token');
      const config = {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      };
      
      // Get active emergency alerts
      const response = await axios.get('/emergency/alerts?status=active', config);
      setLiveEmergencyAlerts(response.data);
    } catch (error) {
      console.error('Failed to fetch live emergency alerts:', error);
    }
  };

  const fetchDashboardData = async () => {
    try {
      const token = localStorage.getItem('token');
      console.log('=== DOCTOR DASHBOARD DEBUG ===');
      console.log('Token:', token);
      console.log('User:', user);
      console.log('User Role:', user?.role);
      
      if (!token) {
        console.error('No token found! User not logged in.');
        return;
      }
      
      const config = {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      };

      // First, get doctor info to get the doctor ID
      const doctorResponse = await axios.get('/doctors/', config);
      const currentDoctor = doctorResponse.data.find(doc => doc.user_id === user?.id);
      console.log('All doctors:', doctorResponse.data);
      console.log('Current user ID:', user?.id);
      console.log('Found current doctor:', currentDoctor);
      
      let finalDoctorInfo = currentDoctor;
      
      if (!currentDoctor && user?.role === 'doctor') {
        console.log('No doctor profile found for doctor user. Creating doctor profile...');
        try {
          // Create doctor profile on the server
          const createResponse = await axios.post('/doctors/create-profile', {}, config);
          console.log('Doctor profile created:', createResponse.data);
          finalDoctorInfo = createResponse.data;
          setDoctorInfo(createResponse.data);
        } catch (createError) {
          console.error('Failed to create doctor profile:', createError);
          // Create a temporary doctor info object for UI purposes
          const tempDoctorInfo = {
            id: user.id, // Use user ID as fallback
            user_id: user.id,
            is_available: true,
            emergency_status: false,
            specialization: 'General Medicine',
            experience_years: 0
          };
          finalDoctorInfo = tempDoctorInfo;
          setDoctorInfo(tempDoctorInfo);
        }
      } else {
        setDoctorInfo(currentDoctor);
      }

      console.log('Making API call to /queues/api/queue...');
      // Use the final doctor info (either found or created)
      const doctorIdToUse = finalDoctorInfo?.id || user?.id;
      const [queueRes, patientsRes, scheduleRes] = await Promise.allSettled([
        axios.get('/queues/api/queue', config),
        axios.get(`/doctors/${doctorIdToUse}/patients`, config),
        axios.get(`/doctors/${doctorIdToUse}/schedule`, config)
      ]);

      console.log('Queue Response Status:', queueRes.status);
      console.log('Queue Response:', queueRes);
      if (queueRes.status === 'fulfilled') {
        console.log('Queue Data:', queueRes.value.data);
        console.log('Queue Data Length:', queueRes.value.data.length);
        console.log('First patient data:', queueRes.value.data[0]);
        queueRes.value.data.forEach((patient, index) => {
          console.log(`Patient ${index + 1}:`, {
            id: patient.id,
            patient_name: patient.patient_name,
            symptoms: patient.symptoms,
            status: patient.status,
            joined_at: patient.joined_at
          });
        });
      } else {
        console.error('Queue Request Failed:', queueRes.reason);
      }

      const queueData = queueRes.status === 'fulfilled' ? queueRes.value.data : [];
      console.log('Setting dashboard data with queue:', queueData);
      
      setDashboardData({
        queue: queueData,
        patients: patientsRes.status === 'fulfilled' ? patientsRes.value.data : [],
        schedule: scheduleRes.status === 'fulfilled' ? scheduleRes.value.data : {}
      });
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handlePatientCall = async (queueId) => {
    try {
      const token = localStorage.getItem('token');
      const config = {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      };
      
      await axios.post(`/queues/api/queue/start/${queueId}`, {}, config);
      // Refresh queue data
      fetchDashboardData();
      alert('Consultation started successfully!');
    } catch (error) {
      console.error('Failed to start consultation:', error);
      alert('Failed to start consultation');
    }
  };

  const handleFinishConsultation = async (queueId) => {
    try {
      const token = localStorage.getItem('token');
      const config = {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      };
      
      await axios.post(`/queues/api/queue/finish/${queueId}`, {}, config);
      // Refresh queue data
      fetchDashboardData();
      alert('Consultation finished successfully!');
    } catch (error) {
      console.error('Failed to finish consultation:', error);
      alert('Failed to finish consultation');
    }
  };

  if (loading) {
    return <LoadingSpinner text={t('common.loading')} />;
  }

  return (
    <div className="container">
      <div className="page-header">
        <h1 className="page-title">👨‍⚕️ {t('doctor.dashboard.title')}</h1>
        <p className="page-subtitle">{t('doctor.dashboard.subtitle')}</p>
      </div>

      {/* Doctor Status Widget */}
      <div style={{ marginBottom: '2rem' }}>
        {doctorInfo ? (
          <DoctorAvailabilityStatus 
            doctorId={doctorInfo.id}
            initialAvailable={doctorInfo.is_available}
            initialEmergency={doctorInfo.emergency_status}
          />
        ) : (
          <div className="doctor-status-widget">
            <div className="current-status">
              <span className="status-icon">⏳</span>
              <span className="status-text">{t('doctor.status.loadingStatus')}</span>
            </div>
            <div style={{ fontSize: '0.9rem', color: '#666', marginTop: '0.5rem' }}>
              {t('doctor.status.waitMessage')}
            </div>
          </div>
        )}
      </div>

      {/* Live Emergency Alerts Section */}
      {liveEmergencyAlerts.length > 0 && (
        <LiveEmergencyAlertsSection 
          alerts={liveEmergencyAlerts} 
          doctorInfo={doctorInfo}
          onRefresh={fetchLiveEmergencyAlerts}
        />
      )}

      {/* Tab Navigation */}
      <div className="tab-navigation">
        {[
          { id: 'queue', label: t('doctor.dashboard.patientQueue'), icon: '⏱️' },
          { id: 'active', label: t('doctor.dashboard.activeConsultations'), icon: '🩺' },
          { id: 'emergency', label: 'Emergency Reports', icon: '🚨' },
          { id: 'history', label: t('doctor.dashboard.patientHistory'), icon: '📋' },
          { id: 'schedule', label: t('doctor.dashboard.schedule'), icon: '📅' }
        ].map(tab => (
          <button
            key={tab.id}
            className={`btn ${activeTab === tab.id ? 'btn-primary' : 'btn-outline'}`}
            onClick={() => setActiveTab(tab.id)}
            data-tab={tab.id}
          >
            {tab.icon} {tab.label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      {activeTab === 'queue' && (
        <>
          {console.log('Passing queue data to QueueTab:', JSON.stringify(dashboardData.queue, null, 2))}
          <QueueTab data={dashboardData.queue} onPatientCall={handlePatientCall} onFinishConsultation={handleFinishConsultation} t={t} />
        </>
      )}
      {activeTab === 'active' && <ActiveConsultationsTab onFinishConsultation={handleFinishConsultation} />}
      {activeTab === 'emergency' && <EmergencyReportsTab doctorInfo={doctorInfo} liveAlerts={liveEmergencyAlerts} />}
      {activeTab === 'history' && <PatientHistoryTab data={dashboardData.patients} />}
      {activeTab === 'schedule' && <ScheduleTab data={dashboardData.schedule} />}
    </div>
  );
};

const QueueTab = ({ data, onPatientCall, onFinishConsultation, t }) => {
  console.log('QueueTab received data:', JSON.stringify(data, null, 2));
  console.log('QueueTab data type:', typeof data);
  console.log('QueueTab data length:', data?.length);
  console.log('QueueTab data is array:', Array.isArray(data));
  
  // Ensure data is an array
  const queueData = Array.isArray(data) ? data : [];
  
  return (
    <div>
      <div className="section-title">
        <h3>{t('doctor.dashboard.waitingPatients')} ({queueData.length})</h3>
      </div>

      {queueData.length === 0 ? (
        <div className="empty-state">
          <div className="empty-illustration">😴</div>
          <h3>{t('doctor.dashboard.noPatients')}</h3>
          <p>{t('doctor.dashboard.noPatientMessage')}</p>
        </div>
      ) : (
        <div className="queue-list">
          {queueData.map((queue, index) => {
            console.log(`Rendering patient ${index + 1}:`, JSON.stringify(queue, null, 2));
            return (
              <InteractiveCard
                key={queue.id}
                className="patient-queue-card"
              >
                <div className="patient-queue-info">
                  <div className="patient-details">
                    <h4>{queue.patient_name || t('doctor.dashboard.patientName')}</h4>
                <p className="patient-meta">
                  {t('doctor.dashboard.joinedAt')}: {queue.joined_at ? new Date(queue.joined_at).toLocaleString() : 'Unknown'}
                </p>
                <div className="symptoms">
                  <strong>{t('doctor.dashboard.symptoms')}:</strong> {queue.symptoms || 'No symptoms provided'}
                </div>
                <div className="urgency-indicator">
                  <span className="wait-time">
                    {t('doctor.dashboard.waitingTime')}: {queue.joined_at ? 
                      Math.floor((new Date() - new Date(queue.joined_at)) / 60000) : 0} minutes
                  </span>
                  <span className="status-badge">
                    {t('doctor.dashboard.status')}: {queue.status}
                  </span>
                </div>
              </div>
              <div className="patient-actions">
                {queue.status === 'waiting' && (
                  <button
                    className="btn btn-primary"
                    onClick={() => onPatientCall(queue.id)}
                  >
                    {t('buttons.startConsultation')}
                  </button>
                )}
                {queue.status === 'in_consultation' && (
                  <button
                    className="btn btn-success"
                    onClick={() => onFinishConsultation(queue.id)}
                  >
                    {t('buttons.finishConsultation')}
                  </button>
                )}
                <button className="btn btn-outline btn-sm">
                  📋 View History
                </button>
              </div>
            </div>
          </InteractiveCard>
            );
          })}
        </div>
      )}
    </div>
  );
};

const ActiveConsultationsTab = ({ onFinishConsultation }) => {
  const [activeConsultations, setActiveConsultations] = useState([]);

  useEffect(() => {
    fetchActiveConsultations();
  }, []);

  const fetchActiveConsultations = async () => {
    try {
      const token = localStorage.getItem('token');
      const config = {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      };
      
      // Get in-progress consultations from the consultation queue
      const response = await axios.get('/queues/api/queue', config);
      console.log('All queue data for active consultations:', JSON.stringify(response.data, null, 2));
      const inProgressConsultations = response.data.filter(queue => queue.status === 'in_consultation');
      console.log('Filtered in_consultation patients:', JSON.stringify(inProgressConsultations, null, 2));
      setActiveConsultations(inProgressConsultations);
    } catch (error) {
      console.error('Failed to fetch active consultations:', error);
    }
  };

  const endConsultation = async (queueId) => {
    try {
      await onFinishConsultation(queueId);
      fetchActiveConsultations();
    } catch (error) {
      console.error('Failed to end consultation:', error);
    }
  };

  return (
    <div>
      <div className="section-title">
        <h3>Active Consultations ({activeConsultations.length})</h3>
      </div>

      {activeConsultations.length === 0 ? (
        <div className="empty-state">
          <div className="empty-illustration">💬</div>
          <h3>No active consultations</h3>
          <p>Start a consultation from the patient queue.</p>
        </div>
      ) : (
        <div className="consultations-grid">
          {activeConsultations.map(consultation => (
            <InteractiveCard key={consultation.id} className="consultation-card">
              <div className="consultation-header">
                <h4>{consultation.patient_name || 'Unknown Patient'}</h4>
                <span className="consultation-duration">
                  {consultation.joined_at ? 
                    Math.floor((new Date() - new Date(consultation.joined_at)) / 60000) : 0} minutes
                </span>
              </div>
              <div className="consultation-details">
                <p><strong>Symptoms:</strong> {consultation.symptoms || 'No symptoms provided'}</p>
                <p><strong>Started:</strong> {consultation.joined_at ? 
                  new Date(consultation.joined_at).toLocaleTimeString() : 'Unknown'}</p>
                <p><strong>Status:</strong> {consultation.status}</p>
              </div>
              <div className="consultation-actions">
                <button
                  className="btn btn-success"
                  onClick={() => endConsultation(consultation.id)}
                >
                  ✅ Complete Consultation
                </button>
                <button className="btn btn-outline">
                  📝 Add Notes
                </button>
              </div>
            </InteractiveCard>
          ))}
        </div>
      )}
    </div>
  );
};

const ScheduleTab = ({ data }) => (
  <div>
    <div className="section-title">
      <h3>Today's Schedule</h3>
    </div>

    <InteractiveCard title="Working Hours" className="schedule-card">
      <div className="schedule-info">
        <div className="schedule-item">
          <span className="schedule-label">Start Time:</span>
          <span className="schedule-value">{data.start_time || '9:00 AM'}</span>
        </div>
        <div className="schedule-item">
          <span className="schedule-label">End Time:</span>
          <span className="schedule-value">{data.end_time || '5:00 PM'}</span>
        </div>
        <div className="schedule-item">
          <span className="schedule-label">Break Time:</span>
          <span className="schedule-value">{data.break_time || '1:00 PM - 2:00 PM'}</span>
        </div>
        <div className="schedule-item">
          <span className="schedule-label">Specialization:</span>
          <span className="schedule-value">{data.specialization || 'General Medicine'}</span>
        </div>
      </div>
      
      <div className="schedule-actions">
        <button className="btn btn-outline">
          📅 Update Schedule
        </button>
        <button className="btn btn-outline">
          🚫 Mark Unavailable
        </button>
      </div>
    </InteractiveCard>

    <InteractiveCard title="Statistics" className="stats-card">
      <div className="stats-grid">
        <div className="stat-item">
          <span className="stat-number">{data.consultations_today || 0}</span>
          <span className="stat-description">Consultations Today</span>
        </div>
        <div className="stat-item">
          <span className="stat-number">{data.avg_consultation_time || 0}m</span>
          <span className="stat-description">Avg Consultation Time</span>
        </div>
        <div className="stat-item">
          <span className="stat-number">{data.patient_satisfaction || 0}%</span>
          <span className="stat-description">Patient Satisfaction</span>
        </div>
        <div className="stat-item">
          <span className="stat-number">{data.total_patients_helped || 0}</span>
          <span className="stat-description">Total Patients Helped</span>
        </div>
      </div>
    </InteractiveCard>
  </div>
);

const EmergencyReportsTab = ({ doctorInfo, liveAlerts = [] }) => {
  const [emergencyReports, setEmergencyReports] = useState([]);
  const [allEmergencyReports, setAllEmergencyReports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeFilter, setActiveFilter] = useState('assigned');

  useEffect(() => {
    fetchEmergencyReports();
    // Refresh every 30 seconds for real-time updates
    const interval = setInterval(fetchEmergencyReports, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchEmergencyReports = async () => {
    try {
      const token = localStorage.getItem('token');
      const config = {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      };

      const [assignedRes, allRes] = await Promise.allSettled([
        axios.get('/emergency/alerts/doctor-assigned', config),
        axios.get('/emergency/alerts', config)
      ]);

      if (assignedRes.status === 'fulfilled') {
        setEmergencyReports(assignedRes.value.data);
      }
      if (allRes.status === 'fulfilled') {
        setAllEmergencyReports(allRes.value.data);
      }
    } catch (error) {
      console.error('Failed to fetch emergency reports:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleAssignAlert = async (alertId) => {
    try {
      const token = localStorage.getItem('token');
      const config = {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      };

      await axios.put(`/emergency/alert/${alertId}/assign/${doctorInfo.id}`, {}, config);
      fetchEmergencyReports();
      alert('Emergency alert assigned successfully!');
    } catch (error) {
      console.error('Failed to assign emergency alert:', error);
      alert('Failed to assign emergency alert');
    }
  };

  const handleResolveAlert = async (alertId) => {
    try {
      const token = localStorage.getItem('token');
      const config = {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      };

      await axios.put(`/emergency/alert/${alertId}/resolve`, {}, config);
      fetchEmergencyReports();
      alert('Emergency alert resolved successfully!');
    } catch (error) {
      console.error('Failed to resolve emergency alert:', error);
      alert('Failed to resolve emergency alert');
    }
  };

  const getDisplayReports = () => {
    switch (activeFilter) {
      case 'assigned':
        return emergencyReports;
      case 'all':
        return allEmergencyReports;
      case 'active':
        return allEmergencyReports.filter(report => report.status === 'active');
      case 'resolved':
        return allEmergencyReports.filter(report => report.status === 'resolved');
      default:
        return emergencyReports;
    }
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Loading emergency reports...</p>
      </div>
    );
  }

  const displayReports = getDisplayReports();

  return (
    <div>
      <div className="section-title">
        <h3>🚨 Emergency Reports</h3>
        <p>Manage and respond to emergency alerts</p>
      </div>

      {/* Filter Tabs */}
      <div className="filter-tabs" style={{ marginBottom: '1rem' }}>
        {[
          { id: 'assigned', label: `Assigned to Me (${emergencyReports.length})`, icon: '👨‍⚕️' },
          { id: 'active', label: `Active Alerts (${allEmergencyReports.filter(r => r.status === 'active').length})`, icon: '🚨' },
          { id: 'all', label: `All Reports (${allEmergencyReports.length})`, icon: '📋' },
          { id: 'resolved', label: `Resolved (${allEmergencyReports.filter(r => r.status === 'resolved').length})`, icon: '✅' }
        ].map(filter => (
          <button
            key={filter.id}
            className={`btn ${activeFilter === filter.id ? 'btn-primary' : 'btn-outline'} btn-sm`}
            onClick={() => setActiveFilter(filter.id)}
          >
            {filter.icon} {filter.label}
          </button>
        ))}
      </div>

      {displayReports.length === 0 ? (
        <div className="empty-state">
          <div className="empty-illustration">🏥</div>
          <h3>No Emergency Reports</h3>
          <p>
            {activeFilter === 'assigned' 
              ? 'No emergency alerts assigned to you at the moment.' 
              : `No ${activeFilter} emergency reports found.`}
          </p>
        </div>
      ) : (
        <div className="emergency-reports-list">
          {displayReports.map(report => (
            <InteractiveCard key={report.id} className="emergency-report-card">
              <div className="emergency-report-header">
                <div className="emergency-type">
                  <span className="emergency-icon">
                    {report.alert_type === 'cardiac' ? '❤️' :
                     report.alert_type === 'respiratory' ? '🫁' :
                     report.alert_type === 'trauma' ? '🩹' :
                     report.alert_type === 'stroke' ? '🧠' :
                     report.alert_type === 'poisoning' ? '☠️' :
                     report.alert_type === 'allergic' ? '🤧' : '🚨'}
                  </span>
                  <div>
                    <h4>{report.alert_type.toUpperCase()} Emergency</h4>
                    <p className="report-time">
                      {new Date(report.created_at).toLocaleString()}
                    </p>
                  </div>
                </div>
                <span className={`status-badge ${
                  report.status === 'active' ? 'status-emergency' :
                  report.status === 'assigned' ? 'status-busy' : 'status-success'
                }`}>
                  {report.status.toUpperCase()}
                </span>
              </div>

              <div className="emergency-report-content">
                <div className="report-details">
                  <p><strong>Location:</strong> {report.location}</p>
                  <p><strong>Description:</strong> {report.description}</p>
                  <p><strong>Patient ID:</strong> {report.patient_id}</p>
                  {report.resolved_at && (
                    <p><strong>Resolved:</strong> {new Date(report.resolved_at).toLocaleString()}</p>
                  )}
                </div>

                <div className="report-actions">
                  {report.status === 'active' && !report.doctor_id && (
                    <button
                      className="btn btn-danger"
                      onClick={() => handleAssignAlert(report.id)}
                    >
                      🏥 Assign to Me
                    </button>
                  )}
                  {report.status === 'assigned' && report.doctor_id === doctorInfo?.id && (
                    <button
                      className="btn btn-success"
                      onClick={() => handleResolveAlert(report.id)}
                    >
                      ✅ Mark Resolved
                    </button>
                  )}
                  <button className="btn btn-outline btn-sm">
                    👤 View Patient Details
                  </button>
                </div>
              </div>
            </InteractiveCard>
          ))}
        </div>
      )}

      {/* Emergency Statistics */}
      <InteractiveCard title="Emergency Statistics" className="stats-card" style={{ marginTop: '2rem' }}>
        <div className="stats-grid">
          <div className="stat-item">
            <span className="stat-number">{emergencyReports.length}</span>
            <span className="stat-description">Assigned to You</span>
          </div>
          <div className="stat-item">
            <span className="stat-number">{allEmergencyReports.filter(r => r.status === 'active').length}</span>
            <span className="stat-description">Active Alerts</span>
          </div>
          <div className="stat-item">
            <span className="stat-number">{allEmergencyReports.filter(r => r.status === 'resolved').length}</span>
            <span className="stat-description">Resolved Today</span>
          </div>
          <div className="stat-item">
            <span className="stat-number">
              {allEmergencyReports.length > 0 
                ? Math.round((allEmergencyReports.filter(r => r.status === 'resolved').length / allEmergencyReports.length) * 100)
                : 0}%
            </span>
            <span className="stat-description">Resolution Rate</span>
          </div>
        </div>
      </InteractiveCard>
    </div>
  );
};

const LiveEmergencyAlertsSection = ({ alerts, doctorInfo, onRefresh }) => {
  const [assigningAlerts, setAssigningAlerts] = useState(new Set());

  const handleQuickAssign = async (alertId) => {
    // Prevent multiple clicks
    if (assigningAlerts.has(alertId)) {
      return;
    }

    setAssigningAlerts(prev => new Set([...prev, alertId]));

    try {
      const token = localStorage.getItem('token');
      const config = {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      };

      // Use the new simplified endpoint
      const response = await axios.put(`/emergency/alert/${alertId}/assign-to-me`, {}, config);
      
      // Show success message with details
      const assignmentData = response.data;
      const successMessage = `✅ Emergency Alert Assigned Successfully!\n\nAlert ID: ${assignmentData.alert_id}\nPatient: ${assignmentData.patient_name || 'Unknown'}\nType: ${assignmentData.alert_type?.toUpperCase()}\nLocation: ${assignmentData.location}\n\nYou are now responsible for this emergency.`;
      
      alert(successMessage);
      
      // Refresh the alerts immediately
      onRefresh();
      
    } catch (error) {
      console.error('Failed to assign emergency alert:', error);
      
      // Show specific error message
      let errorMessage = 'Failed to assign emergency alert. Please try again.';
      if (error.response?.data?.detail) {
        const detail = error.response.data.detail;
        
        if (detail.includes('already assigned')) {
          errorMessage = `⚠️ Assignment Failed\n\n${detail}\n\nThe alert list will be refreshed.`;
          // Refresh to show current state
          onRefresh();
        } else if (detail.includes('not available')) {
          errorMessage = `⚠️ Assignment Failed\n\n${detail}\n\nPlease update your availability status in the dashboard.`;
        } else if (detail.includes('Doctor profile not found')) {
          errorMessage = '⚠️ Assignment Failed\n\nYour doctor profile is not found. Please contact support.';
        } else {
          errorMessage = `⚠️ Assignment Failed\n\n${detail}`;
        }
      } else if (error.response?.status === 403) {
        errorMessage = '⚠️ Access Denied\n\nYou are not authorized to assign emergency alerts. Please ensure you are logged in as a doctor.';
      } else if (error.response?.status === 404) {
        errorMessage = '⚠️ Alert Not Found\n\nThe emergency alert may have been resolved or assigned to another doctor.';
        // Refresh to show current state
        onRefresh();
      } else if (error.response?.status >= 500) {
        errorMessage = '⚠️ Server Error\n\nA server error occurred. Please try again in a moment.';
      }
      
      alert(errorMessage);
    } finally {
      setAssigningAlerts(prev => {
        const newSet = new Set(prev);
        newSet.delete(alertId);
        return newSet;
      });
    }
  };

  const getEmergencyIcon = (alertType) => {
    switch (alertType) {
      case 'cardiac': return '❤️';
      case 'respiratory': return '🫁';
      case 'trauma': return '🩹';
      case 'stroke': return '🧠';
      case 'poisoning': return '☠️';
      case 'allergic': return '🤧';
      default: return '🚨';
    }
  };

  const getTimeAgo = (createdAt) => {
    const now = new Date();
    const created = new Date(createdAt);
    const diffMinutes = Math.floor((now - created) / 60000);
    
    if (diffMinutes < 1) return 'Just now';
    if (diffMinutes < 60) return `${diffMinutes}m ago`;
    const diffHours = Math.floor(diffMinutes / 60);
    if (diffHours < 24) return `${diffHours}h ago`;
    return `${Math.floor(diffHours / 24)}d ago`;
  };

  return (
    <>
      <style>
        {`
          @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.1); }
            100% { transform: scale(1); }
          }
          
          .emergency-alert-new {
            animation: slideInFromTop 0.5s ease-out;
          }
          
          @keyframes slideInFromTop {
            0% { transform: translateY(-20px); opacity: 0; }
            100% { transform: translateY(0); opacity: 1; }
          }
          
          .live-emergency-section {
            position: relative;
          }
          
          .live-emergency-section::before {
            content: '';
            position: absolute;
            top: -2px;
            left: -2px;
            right: -2px;
            bottom: -2px;
            background: linear-gradient(45deg, #ffc107, #ff6b6b, #ffc107);
            border-radius: 14px;
            z-index: -1;
            animation: borderGlow 3s ease-in-out infinite;
          }
          
          @keyframes borderGlow {
            0%, 100% { opacity: 0.7; }
            50% { opacity: 1; }
          }
        `}
      </style>
      <div className="live-emergency-section" style={{ 
        marginBottom: '2rem',
        padding: '1rem',
        backgroundColor: '#fff3cd',
        border: '2px solid #ffc107',
        borderRadius: '12px',
        boxShadow: '0 4px 12px rgba(255, 193, 7, 0.2)',
        position: 'relative'
      }}>
      <div style={{ 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'space-between',
        marginBottom: '1rem'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <span style={{ fontSize: '1.5rem', animation: 'pulse 2s infinite' }}>🚨</span>
          <h3 style={{ margin: 0, color: '#856404' }}>
            LIVE EMERGENCY ALERTS ({alerts.length})
          </h3>
        </div>
        <div style={{ fontSize: '0.9rem', color: '#856404' }}>
          Updates every 15 seconds
        </div>
      </div>

      <div className="emergency-alerts-grid" style={{ 
        display: 'grid', 
        gap: '1rem',
        gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))'
      }}>
        {alerts.slice(0, 4).map(alert => (
          <div key={alert.id} style={{
            padding: '1rem',
            backgroundColor: '#fff',
            border: '1px solid #ffc107',
            borderRadius: '8px',
            position: 'relative'
          }}>
            {/* Priority Badge */}
            <div style={{
              position: 'absolute',
              top: '0.5rem',
              right: '0.5rem',
              backgroundColor: '#dc3545',
              color: 'white',
              padding: '0.25rem 0.5rem',
              borderRadius: '12px',
              fontSize: '0.75rem',
              fontWeight: 'bold'
            }}>
              URGENT
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
              <span style={{ fontSize: '1.2rem' }}>
                {getEmergencyIcon(alert.alert_type)}
              </span>
              <div>
                <h4 style={{ margin: 0, fontSize: '1rem' }}>
                  {alert.alert_type.toUpperCase()} Emergency
                </h4>
                <p style={{ margin: 0, fontSize: '0.8rem', color: '#666' }}>
                  {getTimeAgo(alert.created_at)}
                </p>
              </div>
            </div>

            <div style={{ marginBottom: '0.75rem' }}>
              <p style={{ margin: '0 0 0.25rem 0', fontSize: '0.9rem' }}>
                <strong>Patient:</strong> {alert.patient_name || `ID: ${alert.patient_id}`}
              </p>
              <p style={{ margin: '0 0 0.25rem 0', fontSize: '0.9rem' }}>
                <strong>Location:</strong> {alert.location}
              </p>
              <p style={{ margin: 0, fontSize: '0.9rem' }}>
                <strong>Description:</strong> {alert.description.length > 50 
                  ? `${alert.description.substring(0, 50)}...` 
                  : alert.description}
              </p>
            </div>

            <div style={{ display: 'flex', gap: '0.5rem' }}>
              {!alert.doctor_id && (
                <button
                  className="btn btn-danger btn-sm"
                  onClick={() => handleQuickAssign(alert.id)}
                  disabled={assigningAlerts.has(alert.id)}
                  style={{ 
                    flex: 1, 
                    fontSize: '0.8rem',
                    opacity: assigningAlerts.has(alert.id) ? 0.6 : 1,
                    cursor: assigningAlerts.has(alert.id) ? 'not-allowed' : 'pointer'
                  }}
                >
                  {assigningAlerts.has(alert.id) ? '⏳ Assigning...' : '🏥 Assign to Me'}
                </button>
              )}
              <button 
                className="btn btn-outline btn-sm"
                style={{ fontSize: '0.8rem' }}
                onClick={() => {
                  // Switch to emergency tab and scroll to this alert
                  document.querySelector('[data-tab="emergency"]')?.click();
                }}
              >
                View Details
              </button>
            </div>
          </div>
        ))}
      </div>

      {alerts.length > 4 && (
        <div style={{ 
          textAlign: 'center', 
          marginTop: '1rem',
          padding: '0.5rem',
          backgroundColor: 'rgba(255, 255, 255, 0.7)',
          borderRadius: '8px'
        }}>
          <p style={{ margin: 0, color: '#856404' }}>
            +{alerts.length - 4} more emergency alerts. 
            <button 
              className="btn btn-link"
              style={{ color: '#856404', textDecoration: 'underline' }}
              onClick={() => {
                document.querySelector('[data-tab="emergency"]')?.click();
              }}
            >
              View all in Emergency Reports tab
            </button>
          </p>
        </div>
      )}
      </div>
    </>
  );
};

export default DoctorDashboard;
