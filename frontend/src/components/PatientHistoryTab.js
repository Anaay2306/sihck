import React from 'react';
import InteractiveCard from './InteractiveCard';

const PatientHistoryTab = ({ data = [] }) => {
  return (
    <div>
      <div className="section-title">
        <h3>Recent Patients</h3>
        <p>View your recent patient consultations and history</p>
      </div>

      {data.length === 0 ? (
        <div className="empty-state">
          <div className="empty-illustration">👥</div>
          <h3>No Patient History</h3>
          <p>Your recent patient consultations will appear here.</p>
        </div>
      ) : (
        <div className="patients-grid">
          {data.map(patient => (
            <InteractiveCard key={patient.id} className="patient-history-card">
              <div className="patient-info">
                <h4>{patient.name || 'Unknown Patient'}</h4>
                <p className="patient-meta">
                  Last visit: {patient.last_consultation ? 
                    new Date(patient.last_consultation).toLocaleDateString() : 
                    'No previous visits'}
                </p>
                <div className="consultation-summary">
                  <p><strong>Last diagnosis:</strong> {patient.last_diagnosis || 'Not available'}</p>
                  <p><strong>Prescribed:</strong> {patient.last_prescription || 'No prescriptions'}</p>
                </div>
              </div>
              <div className="patient-stats">
                <div className="stat">
                  <span className="stat-value">{patient.total_consultations || 0}</span>
                  <span className="stat-label">Total Visits</span>
                </div>
                <div className="stat">
                  <span className="stat-value">{patient.health_score || 'N/A'}</span>
                  <span className="stat-label">Health Score</span>
                </div>
              </div>
              <div className="patient-actions">
                <button className="btn btn-outline btn-sm">
                  📋 View Full History
                </button>
                <button className="btn btn-primary btn-sm">
                  💬 Start Consultation
                </button>
              </div>
            </InteractiveCard>
          ))}
        </div>
      )}
    </div>
  );
};

export default PatientHistoryTab;
