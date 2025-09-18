import React, { useState, useEffect, useContext } from 'react';
import { AuthContext } from '../App';
import InteractiveCard from '../components/InteractiveCard';
import LoadingSpinner from '../components/LoadingSpinner';
import axios from 'axios';

const PatientConsultation = () => {
  const { user } = useContext(AuthContext);
  const [queuePosition, setQueuePosition] = useState(null);
  const [availableDoctors, setAvailableDoctors] = useState([]);
  const [selectedDoctor, setSelectedDoctor] = useState(null);
  const [symptoms, setSymptoms] = useState('');
  const [urgency, setUrgency] = useState('normal');
  const [loading, setLoading] = useState(false);
  const [inQueue, setInQueue] = useState(false);
  const [estimatedWaitTime, setEstimatedWaitTime] = useState(null);
  const [activeTab, setActiveTab] = useState('consultation');
  const [emergencyReports, setEmergencyReports] = useState([]);

  useEffect(() => {
    fetchAvailableDoctors();
    checkQueueStatus();
    fetchEmergencyReports();
  }, []);

  const fetchEmergencyReports = async () => {
    try {
      const token = localStorage.getItem('token');
      const config = {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      };
      
      const response = await axios.get('/emergency/alerts/my-reports', config);
      setEmergencyReports(response.data);
    } catch (error) {
      console.error('Error fetching emergency reports:', error);
    }
  };

  const fetchAvailableDoctors = async () => {
    try {
      const response = await axios.get('/doctors/available');
      setAvailableDoctors(response.data);
    } catch (error) {
      console.error('Error fetching doctors:', error);
    }
  };

  const checkQueueStatus = async () => {
    try {
      const response = await axios.get('/queues/my-position');
      if (response.data.position) {
        setQueuePosition(response.data.position);
        setEstimatedWaitTime(response.data.estimated_wait);
        setInQueue(true);
      }
    } catch (error) {
      console.error('Error checking queue status:', error);
    }
  };

  const joinQueue = async () => {
    if (!selectedDoctor || !symptoms.trim()) {
      alert('Please select a doctor and describe your symptoms');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post('/queues/join', {
        doctor_id: selectedDoctor.id,
        symptoms: symptoms,
        urgency: urgency
      });
      
      setQueuePosition(response.data.position);
      setEstimatedWaitTime(response.data.estimated_wait);
      setInQueue(true);
    } catch (error) {
      console.error('Error joining queue:', error);
      alert('Failed to join consultation queue');
    } finally {
      setLoading(false);
    }
  };

  const leaveQueue = async () => {
    setLoading(true);
    try {
      await axios.delete('/queues/leave');
      setQueuePosition(null);
      setEstimatedWaitTime(null);
      setInQueue(false);
    } catch (error) {
      console.error('Error leaving queue:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <LoadingSpinner text="Processing your request..." />;
  }

  return (
    <div className="container">
      <div className="main-content">
        <h1 className="page-title">Patient Dashboard</h1>
        
        {/* Tab Navigation */}
        <div className="tab-navigation" style={{ marginBottom: '2rem' }}>
          {[
            { id: 'consultation', label: 'Consultation Queue', icon: '🩺' },
            { id: 'emergency', label: `Emergency Reports (${emergencyReports.length})`, icon: '🚨' }
          ].map(tab => (
            <button
              key={tab.id}
              className={`btn ${activeTab === tab.id ? 'btn-primary' : 'btn-outline'}`}
              onClick={() => setActiveTab(tab.id)}
            >
              {tab.icon} {tab.label}
            </button>
          ))}
        </div>

        {/* Tab Content */}
        {activeTab === 'consultation' && (
          <>
            {inQueue ? (
              <div className="queue-status fade-in">
                <InteractiveCard
                  title="You're in the Queue!"
                  subtitle={`Position: ${queuePosition}`}
                  className="queue-status-card"
                >
                  <div className="queue-info-grid">
                    <div className="queue-stat">
                      <span className="stat-label">Estimated Wait Time</span>
                      <span className="stat-value">{estimatedWaitTime} minutes</span>
                    </div>
                    <div className="queue-stat">
                      <span className="stat-label">Doctor</span>
                      <span className="stat-value">{selectedDoctor?.name}</span>
                    </div>
                    <div className="queue-stat">
                      <span className="stat-label">Urgency</span>
                      <span className={`priority priority-${urgency}`}>{urgency}</span>
                    </div>
                  </div>
                  
                  <div className="queue-actions">
                    <button 
                      className="btn btn-danger"
                      onClick={leaveQueue}
                    >
                      Leave Queue
                    </button>
                  </div>
                </InteractiveCard>
              </div>
            ) : (
              <div className="consultation-form fade-in">
                <InteractiveCard
                  title="Request Consultation"
                  subtitle="Select a doctor and describe your symptoms"
                >
                  <div className="form-group">
                    <label className="form-label">Available Doctors</label>
                    <div className="doctors-grid">
                      {availableDoctors.map((doctor) => (
                        <div
                          key={doctor.id}
                          className={`doctor-card ${selectedDoctor?.id === doctor.id ? 'selected' : ''}`}
                          onClick={() => setSelectedDoctor(doctor)}
                        >
                          <div className="doctor-info">
                            <h4>{doctor.name}</h4>
                            <p className="doctor-specialty">{doctor.specialization}</p>
                            <span className="status status-online">Available</span>
                          </div>
                          <div className="doctor-stats">
                            <span className="queue-count">{doctor.queue_count || 0} in queue</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  <div className="form-group">
                    <label className="form-label">Describe Your Symptoms</label>
                    <textarea
                      className="form-control"
                      rows="4"
                      value={symptoms}
                      onChange={(e) => setSymptoms(e.target.value)}
                      placeholder="Please describe your symptoms in detail..."
                    />
                  </div>

                  <div className="form-group">
                    <label className="form-label">Urgency Level</label>
                    <select
                      className="form-control form-select"
                      value={urgency}
                      onChange={(e) => setUrgency(e.target.value)}
                    >
                      <option value="normal">Normal</option>
                      <option value="urgent">Urgent</option>
                      <option value="emergency">Emergency</option>
                    </select>
                  </div>

                  <button
                    className="btn btn-primary btn-large"
                    onClick={joinQueue}
                    disabled={!selectedDoctor || !symptoms.trim()}
                  >
                    Join Consultation Queue
                  </button>
                </InteractiveCard>
              </div>
            )}
          </>
        )}

        {activeTab === 'emergency' && (
          <PatientEmergencyReports 
            emergencyReports={emergencyReports} 
            onRefresh={fetchEmergencyReports}
          />
        )}
      </div>
    </div>
  );
};

const PatientEmergencyReports = ({ emergencyReports, onRefresh }) => {
  const [showCreateAlert, setShowCreateAlert] = useState(false);

  const getStatusColor = (status) => {
    switch (status) {
      case 'active':
        return 'status-emergency';
      case 'assigned':
        return 'status-busy';
      case 'resolved':
        return 'status-success';
      default:
        return 'status-pending';
    }
  };

  const getEmergencyIcon = (alertType) => {
    switch (alertType) {
      case 'cardiac':
        return '❤️';
      case 'respiratory':
        return '🫁';
      case 'trauma':
        return '🩹';
      case 'stroke':
        return '🧠';
      case 'poisoning':
        return '☠️';
      case 'allergic':
        return '🤧';
      default:
        return '🚨';
    }
  };

  const handleCreateAlert = async (alertData) => {
    try {
      const token = localStorage.getItem('token');
      
      const response = await axios.post('/emergency/alert', alertData, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });
      
      onRefresh();
      setShowCreateAlert(false);
      
      // Show success message with alert details
      const alertInfo = response.data;
      const successMessage = `Emergency alert created successfully!\n\nAlert ID: ${alertInfo.id}\nType: ${alertInfo.alert_type.toUpperCase()}\nStatus: ${alertInfo.status.toUpperCase()}\n\n${alertInfo.status === 'assigned' ? 'A doctor has been assigned to your case.' : 'Your alert is active and waiting for assignment.'}`;
      
      alert(successMessage);
    } catch (error) {
      console.error('Failed to create emergency alert:', error);
      
      // Show specific error message based on error type
      let errorMessage = 'Failed to create emergency alert. Please call the emergency hotline (108).';
      let errorTitle = 'Emergency Alert Failed';
      
      if (error.response?.data?.detail) {
        const detail = error.response.data.detail;
        
        if (detail.includes('Patient profile not found')) {
          errorTitle = 'Profile Incomplete';
          errorMessage = 'Your patient profile is not complete. Please complete your profile in the settings before creating emergency alerts.\n\nFor immediate emergencies, call 108.';
        } else if (detail.includes('Only patients can create emergency alerts')) {
          errorTitle = 'Authorization Error';
          errorMessage = `Authentication issue: ${detail}\n\nPlease log out and log back in as a patient. If the problem persists, contact support.\n\nFor immediate emergencies, call 108.`;
        } else if (detail.includes('required')) {
          errorTitle = 'Missing Information';
          errorMessage = `Please fill in all required fields: ${detail}`;
        } else {
          errorMessage = `Error: ${detail}`;
        }
      } else if (error.response?.status === 401) {
        errorTitle = 'Authentication Required';
        errorMessage = 'Your session has expired. Please log in again.\n\nFor immediate emergencies, call 108.';
        // Optionally redirect to login
        // window.location.href = '/login';
      } else if (error.response?.status === 403) {
        errorTitle = 'Access Denied';
        errorMessage = 'You are not authorized to create emergency alerts. Please ensure you are logged in as a patient.\n\nFor immediate emergencies, call 108.';
      } else if (error.response?.status === 404) {
        errorTitle = 'Profile Not Found';
        errorMessage = 'Patient profile not found. Please complete your profile first.\n\nFor immediate emergencies, call 108.';
      } else if (error.response?.status >= 500) {
        errorTitle = 'Server Error';
        errorMessage = 'Server error occurred. Please try again in a few moments.\n\nFor immediate emergencies, call 108.';
      }
      
      alert(`${errorTitle}\n\n${errorMessage}`);
    }
  };

  return (
    <div>
      <div className="section-title">
        <h3>🚨 My Emergency Reports</h3>
        <p>Track your emergency alerts and their status</p>
      </div>

      {/* Quick Emergency Action */}
      <InteractiveCard className="emergency-quick-action" style={{ marginBottom: '2rem', backgroundColor: '#fff3cd', border: '1px solid #ffc107' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <div style={{ fontSize: '2rem' }}>🚨</div>
          <div style={{ flex: 1 }}>
            <h4 style={{ margin: 0, color: '#856404' }}>Need Emergency Help?</h4>
            <p style={{ margin: '0.5rem 0 0 0', color: '#856404' }}>
              For life-threatening emergencies, call 108 immediately
            </p>
          </div>
          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <a href="tel:108" className="btn btn-danger">
              📞 Call 108
            </a>
            <button 
              className="btn btn-warning"
              onClick={() => setShowCreateAlert(true)}
            >
              🚨 Report Emergency
            </button>
          </div>
        </div>
      </InteractiveCard>

      {/* Emergency Reports List */}
      {emergencyReports.length === 0 ? (
        <div className="empty-state">
          <div className="empty-illustration">🏥</div>
          <h3>No Emergency Reports</h3>
          <p>You haven't reported any emergencies yet. We hope you stay healthy!</p>
          <button 
            className="btn btn-warning"
            onClick={() => setShowCreateAlert(true)}
          >
            🚨 Report Emergency
          </button>
        </div>
      ) : (
        <div className="emergency-reports-grid">
          {emergencyReports.map(report => (
            <InteractiveCard key={report.id} className="patient-emergency-report-card">
              <div className="emergency-report-header">
                <div className="emergency-type">
                  <span className="emergency-icon" style={{ fontSize: '1.5rem' }}>
                    {getEmergencyIcon(report.alert_type)}
                  </span>
                  <div>
                    <h4>{report.alert_type.toUpperCase()} Emergency</h4>
                    <p className="report-time" style={{ margin: 0, fontSize: '0.9rem', color: '#666' }}>
                      Reported: {new Date(report.created_at).toLocaleString()}
                    </p>
                  </div>
                </div>
                <span className={`status-badge ${getStatusColor(report.status)}`}>
                  {report.status.toUpperCase()}
                </span>
              </div>

              <div className="emergency-report-content" style={{ marginTop: '1rem' }}>
                <div className="report-details">
                  <p><strong>Location:</strong> {report.location}</p>
                  <p><strong>Description:</strong> {report.description}</p>
                  {report.doctor_id && (
                    <p><strong>Status:</strong> Assigned to medical professional</p>
                  )}
                  {report.resolved_at && (
                    <p><strong>Resolved:</strong> {new Date(report.resolved_at).toLocaleString()}</p>
                  )}
                </div>

                <div className="report-status-timeline" style={{ marginTop: '1rem', padding: '1rem', backgroundColor: '#f8f9fa', borderRadius: '8px' }}>
                  <h5 style={{ margin: '0 0 0.5rem 0' }}>Status Timeline:</h5>
                  <div className="timeline-item">
                    <span className="timeline-dot active"></span>
                    <span>Emergency reported - {new Date(report.created_at).toLocaleString()}</span>
                  </div>
                  {report.doctor_id && (
                    <div className="timeline-item">
                      <span className="timeline-dot active"></span>
                      <span>Assigned to medical professional</span>
                    </div>
                  )}
                  {report.resolved_at && (
                    <div className="timeline-item">
                      <span className="timeline-dot active"></span>
                      <span>Emergency resolved - {new Date(report.resolved_at).toLocaleString()}</span>
                    </div>
                  )}
                  {report.status === 'active' && !report.doctor_id && (
                    <div className="timeline-item pending">
                      <span className="timeline-dot pending"></span>
                      <span>Waiting for medical professional assignment...</span>
                    </div>
                  )}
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
            <span className="stat-description">Total Reports</span>
          </div>
          <div className="stat-item">
            <span className="stat-number">{emergencyReports.filter(r => r.status === 'active').length}</span>
            <span className="stat-description">Active</span>
          </div>
          <div className="stat-item">
            <span className="stat-number">{emergencyReports.filter(r => r.status === 'resolved').length}</span>
            <span className="stat-description">Resolved</span>
          </div>
          <div className="stat-item">
            <span className="stat-number">{emergencyReports.filter(r => r.doctor_id).length}</span>
            <span className="stat-description">Assigned</span>
          </div>
        </div>
      </InteractiveCard>

      {/* Create Emergency Alert Modal */}
      {showCreateAlert && (
        <CreateEmergencyAlertModal 
          onClose={() => setShowCreateAlert(false)}
          onSubmit={handleCreateAlert}
        />
      )}
    </div>
  );
};

const CreateEmergencyAlertModal = ({ onClose, onSubmit }) => {
  const [formData, setFormData] = useState({
    alert_type: '',
    location: '',
    description: ''
  });
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await onSubmit(formData);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="modal-overlay">
      <div className="modal">
        <div className="modal-header">
          <h3 style={{ color: '#dc3545' }}>🚨 Report Emergency</h3>
          <button className="modal-close" onClick={onClose}>×</button>
        </div>
        
        <div className="alert alert-warning">
          <strong>For life-threatening emergencies, call 108 immediately!</strong>
        </div>
        
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label">Emergency Type *</label>
            <select
              className="form-control form-select"
              value={formData.alert_type}
              onChange={(e) => setFormData({...formData, alert_type: e.target.value})}
              required
            >
              <option value="">Select emergency type</option>
              <option value="cardiac">Cardiac Emergency</option>
              <option value="respiratory">Breathing Problems</option>
              <option value="trauma">Injury/Trauma</option>
              <option value="stroke">Stroke</option>
              <option value="poisoning">Poisoning</option>
              <option value="allergic">Severe Allergic Reaction</option>
              <option value="other">Other Emergency</option>
            </select>
          </div>
          
          <div className="form-group">
            <label className="form-label">Location *</label>
            <input
              type="text"
              className="form-control"
              value={formData.location}
              onChange={(e) => setFormData({...formData, location: e.target.value})}
              placeholder="Exact location or nearest landmark"
              required
            />
          </div>
          
          <div className="form-group">
            <label className="form-label">Description *</label>
            <textarea
              className="form-control"
              rows="4"
              value={formData.description}
              onChange={(e) => setFormData({...formData, description: e.target.value})}
              placeholder="Describe the emergency situation in detail..."
              required
            />
          </div>
          
          <div style={{ display: 'flex', gap: '1rem' }}>
            <button 
              type="submit" 
              className="btn btn-danger"
              disabled={submitting}
              style={{ flex: 1 }}
            >
              {submitting ? 'Sending Alert...' : '🚨 Send Emergency Alert'}
            </button>
            <button 
              type="button"
              onClick={onClose}
              className="btn btn-secondary"
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default PatientConsultation;
