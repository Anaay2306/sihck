import React, { useState, useEffect, useContext } from 'react';
import { AuthContext } from '../App';
import InteractiveCard from '../components/InteractiveCard';
import LoadingSpinner from '../components/LoadingSpinner';
import HealthRecordsDebugger from '../components/HealthRecordsDebugger';
import Icon from '../components/Icon';
import { getHealthRecordsOffline, saveHealthRecordOffline } from '../utils/offlineStorage';
import axios from 'axios';
import './HealthRecords.css';

const HealthRecords = () => {
  const { user } = useContext(AuthContext);
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [totalRecords, setTotalRecords] = useState(0);
  
  // Filter states
  const [recordType, setRecordType] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [doctorName, setDoctorName] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [viewMode, setViewMode] = useState('cards'); // 'cards' or 'table'
  
  // Pagination
  const [currentPage, setCurrentPage] = useState(1);
  const [recordsPerPage] = useState(10);
  
  const [isOffline, setIsOffline] = useState(!navigator.onLine);
  const [selectedRecord, setSelectedRecord] = useState(null);

  useEffect(() => {
    fetchRecords();
    
    const handleOnlineStatus = () => setIsOffline(!navigator.onLine);
    window.addEventListener('online', handleOnlineStatus);
    window.addEventListener('offline', handleOnlineStatus);
    
    return () => {
      window.removeEventListener('online', handleOnlineStatus);
      window.removeEventListener('offline', handleOnlineStatus);
    };
  }, [recordType, searchTerm, doctorName, startDate, endDate, currentPage]); // eslint-disable-line react-hooks/exhaustive-deps

  const fetchRecords = async () => {
    try {
      setLoading(true);
      
      // Only log in development mode
      if (process.env.NODE_ENV === 'development') {
        console.log('🔍 Fetching health records...', { user: user?.name, role: user?.role });
      }
      
      if (navigator.onLine) {
        const params = new URLSearchParams();
        
        if (recordType !== 'all') params.append('record_type', recordType);
        if (searchTerm) params.append('search', searchTerm);
        if (doctorName) params.append('doctor_name', doctorName);
        if (startDate) params.append('start_date', startDate);
        if (endDate) params.append('end_date', endDate);
        params.append('limit', recordsPerPage.toString());
        params.append('offset', ((currentPage - 1) * recordsPerPage).toString());
        
        const apiUrl = `/records/my-records?${params.toString()}`;
        
        // Only log API calls in development mode
        if (process.env.NODE_ENV === 'development') {
          console.log('📡 API Call:', apiUrl);
        }
        
        const token = localStorage.getItem('token');
        if (!token) {
          if (process.env.NODE_ENV === 'development') {
            console.error('❌ No authentication token found');
          }
          setRecords([]);
          setTotalRecords(0);
          return;
        }
        
        const response = await axios.get(apiUrl, {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });
        
        // Only log responses in development mode
        if (process.env.NODE_ENV === 'development') {
          console.log('✅ API Response:', response.data);
        }
        
        const responseRecords = response.data.records || [];
        const responseTotal = response.data.total || 0;
        
        // Only log record counts in development mode
        if (process.env.NODE_ENV === 'development') {
          console.log(`📊 Received ${responseRecords.length} records (total: ${responseTotal})`);
        }
        
        setRecords(responseRecords);
        setTotalRecords(responseTotal);
        
        // Cache records offline for patients
        if (user?.role === 'patient' && response.data.records) {
          response.data.records.forEach(async (record) => {
            try {
              await saveHealthRecordOffline(record);
            } catch (error) {
              console.warn('Failed to cache record offline:', error);
            }
          });
        }
      } else {
        // Load from offline storage
        if (user?.role === 'patient') {
          try {
            const patientIdStr = localStorage.getItem('patientId');
            const patientId = patientIdStr ? parseInt(patientIdStr) : null;
            
            if (patientId && !isNaN(patientId)) {
              const offlineRecords = await getHealthRecordsOffline(patientId);
              setRecords(offlineRecords || []);
              setTotalRecords(offlineRecords?.length || 0);
            } else {
              console.warn('No valid patient ID found for offline records');
              setRecords([]);
              setTotalRecords(0);
            }
          } catch (offlineError) {
            console.error('Failed to load offline records:', offlineError);
            setRecords([]);
            setTotalRecords(0);
          }
        }
      }
    } catch (error) {
      // Only log detailed errors in development mode
      if (process.env.NODE_ENV === 'development') {
        console.error('❌ Failed to fetch records:', error);
        console.error('Error details:', {
          message: error.message,
          status: error.response?.status,
          statusText: error.response?.statusText,
          data: error.response?.data
        });
        
        // Show user-friendly error message
        if (error.response?.status === 401) {
          console.error('Authentication failed - token may be expired');
        } else if (error.response?.status === 404) {
          console.error('API endpoint not found');
        } else if (error.response?.status === 500) {
          console.error('Server error');
        }
      }
      
      // Fallback to offline storage
      if (user?.role === 'patient') {
        try {
          if (process.env.NODE_ENV === 'development') {
            console.log('🔄 Attempting offline fallback...');
          }
          const patientIdStr = localStorage.getItem('patientId');
          const patientId = patientIdStr ? parseInt(patientIdStr) : null;
          
          if (patientId && !isNaN(patientId)) {
            const offlineRecords = await getHealthRecordsOffline(patientId);
            if (process.env.NODE_ENV === 'development') {
              console.log(`📱 Loaded ${offlineRecords?.length || 0} offline records`);
            }
            setRecords(offlineRecords || []);
            setTotalRecords(offlineRecords?.length || 0);
          } else {
            if (process.env.NODE_ENV === 'development') {
              console.warn('No valid patient ID found for fallback offline records');
            }
            setRecords([]);
            setTotalRecords(0);
          }
        } catch (offlineError) {
          if (process.env.NODE_ENV === 'development') {
            console.error('Failed to load offline records:', offlineError);
          }
          setRecords([]);
          setTotalRecords(0);
        }
      } else {
        setRecords([]);
        setTotalRecords(0);
      }
    } finally {
      setLoading(false);
    }
  };

  const clearFilters = () => {
    setRecordType('all');
    setSearchTerm('');
    setDoctorName('');
    setStartDate('');
    setEndDate('');
    setCurrentPage(1);
  };

  const handleSearch = () => {
    setCurrentPage(1);
    fetchRecords();
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-IN', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getRecordTypeIcon = (type) => {
    switch (type) {
      case 'emergency': return <Icon name="emergency" size={16} />;
      case 'consultation': return <Icon name="stethoscope" size={16} />;
      default: return <Icon name="medical-record" size={16} />;
    }
  };

  const getRecordTypeColor = (type) => {
    switch (type) {
      case 'emergency': return 'var(--color-medical-red)';
      case 'consultation': return 'var(--color-medical-blue)';
      default: return 'var(--color-gray-500)';
    }
  };

  const totalPages = Math.ceil(totalRecords / recordsPerPage);

  const exportRecords = (format, recordsToExport) => {
    try {
      if (format === 'csv') {
        // Generate CSV
        const headers = ['Date', 'Type', 'Doctor/Patient', 'Summary', 'Symptoms', 'Diagnosis', 'Prescriptions', 'Notes'];
        const csvContent = [
          headers.join(','),
          ...recordsToExport.map(record => [
            formatDate(record.date),
            record.type,
            user?.role === 'patient' ? `Dr. ${record.doctor_name}` : record.patient_name,
            `"${record.summary?.replace(/"/g, '""') || ''}"`,
            `"${record.symptoms?.replace(/"/g, '""') || ''}"`,
            `"${record.diagnosis?.replace(/"/g, '""') || ''}"`,
            `"${record.prescriptions?.replace(/"/g, '""') || ''}"`,
            `"${record.notes?.replace(/"/g, '""') || ''}"`
          ].join(','))
        ].join('\n');
        
        const blob = new Blob([csvContent], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `health-records-${new Date().toISOString().split('T')[0]}.csv`;
        a.click();
        window.URL.revokeObjectURL(url);
        
      } else if (format === 'json') {
        // Generate JSON
        const jsonContent = JSON.stringify(recordsToExport, null, 2);
        const blob = new Blob([jsonContent], { type: 'application/json' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `health-records-${new Date().toISOString().split('T')[0]}.json`;
        a.click();
        window.URL.revokeObjectURL(url);
        
      } else if (format === 'pdf') {
        // For PDF, we would typically use a library like jsPDF
        // For now, show a message about PDF generation
        alert(`PDF export functionality would generate a comprehensive PDF report of your ${recordsToExport.length} health records. This would include formatted tables, charts, and detailed medical information suitable for sharing with healthcare providers.`);
      }
    } catch (error) {
      console.error('Export failed:', error);
      alert('Export failed. Please try again.');
    }
  };

  if (loading) {
    return (
      <div className="container">
        <LoadingSpinner />
      </div>
    );
  }

  return (
    <div className="container">
      {/* Debug Component - Remove in production */}
      {process.env.NODE_ENV === 'development' && <HealthRecordsDebugger />}
      
      {/* Header */}
      <div style={{ marginBottom: '2rem' }}>
        <h1 style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-3)' }}>
          <Icon name="medical-record" size={32} color="var(--color-primary-600)" />
          Health Records
        </h1>
        <p>View and manage your comprehensive health history</p>
        {isOffline && (
          <div className="alert alert-warning" style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)' }}>
            <Icon name="alert-circle" size={20} color="var(--color-warning)" />
            You are offline. Showing cached records. Some recent records may not be available.
          </div>
        )}
        
        {/* Debug Info */}
        {process.env.NODE_ENV === 'development' && (
          <div style={{ 
            backgroundColor: '#f8f9fa', 
            padding: '10px', 
            borderRadius: '4px', 
            marginTop: '10px',
            fontSize: '12px',
            fontFamily: 'monospace'
          }}>
            <strong>Debug Info:</strong><br />
            User: {user ? `${user.name} (${user.role})` : 'Not logged in'}<br />
            Records: {records.length} / {totalRecords}<br />
            Loading: {loading ? 'Yes' : 'No'}<br />
            Filters: {JSON.stringify({ recordType, searchTerm, doctorName, startDate, endDate })}
          </div>
        )}
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-4" style={{ marginBottom: '2rem' }}>
        <InteractiveCard className="stats-card">
          <div className="stat-item">
            <Icon name="medical-record" size={24} color="var(--color-primary-600)" className="stat-icon" />
            <div>
              <div className="stat-value">{totalRecords}</div>
              <div className="stat-label">Total Records</div>
            </div>
          </div>
        </InteractiveCard>
        
        <InteractiveCard className="stats-card">
          <div className="stat-item">
            <Icon name="stethoscope" size={24} color="var(--color-medical-blue)" className="stat-icon" />
            <div>
              <div className="stat-value">{records.filter(r => r.type === 'consultation').length}</div>
              <div className="stat-label">Consultations</div>
            </div>
          </div>
        </InteractiveCard>
        
        <InteractiveCard className="stats-card">
          <div className="stat-item">
            <Icon name="emergency" size={24} color="var(--color-medical-red)" className="stat-icon" />
            <div>
              <div className="stat-value">{records.filter(r => r.type === 'emergency').length}</div>
              <div className="stat-label">Emergencies</div>
            </div>
          </div>
        </InteractiveCard>
        
        <InteractiveCard className="stats-card">
          <div className="stat-item">
            <Icon name="calendar" size={24} color="var(--color-gray-600)" className="stat-icon" />
            <div>
              <div className="stat-value" style={{ fontSize: '0.9rem' }}>
                {records.length > 0 ? formatDate(records[0].date).split(',')[0] : 'No records'}
              </div>
              <div className="stat-label">Latest Record</div>
            </div>
          </div>
        </InteractiveCard>
      </div>

      {/* Advanced Filters */}
      <InteractiveCard style={{ marginBottom: '2rem' }}>
        <div className="card-header">
          <h3 style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)' }}>
            <Icon name="search" size={20} color="var(--color-gray-600)" />
            Search & Filter Records
          </h3>
        </div>
        
        <div className="grid grid-3" style={{ marginBottom: '1rem' }}>
          <div className="form-group">
            <label className="form-label">Record Type</label>
            <select
              className="form-control"
              value={recordType}
              onChange={(e) => setRecordType(e.target.value)}
            >
              <option value="all">All Records</option>
              <option value="consultation">Consultations</option>
              <option value="emergency">Emergency Visits</option>
            </select>
          </div>
          
          <div className="form-group">
            <label className="form-label">Search</label>
            <input
              type="text"
              className="form-control"
              placeholder="Search symptoms, diagnosis, notes..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>
          
          {user?.role === 'patient' && (
            <div className="form-group">
              <label className="form-label">Doctor Name</label>
              <input
                type="text"
                className="form-control"
                placeholder="Filter by doctor name..."
                value={doctorName}
                onChange={(e) => setDoctorName(e.target.value)}
              />
            </div>
          )}
        </div>
        
        <div className="grid grid-2" style={{ marginBottom: '1rem' }}>
          <div className="form-group">
            <label className="form-label">From Date</label>
            <input
              type="date"
              className="form-control"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
            />
          </div>
          
          <div className="form-group">
            <label className="form-label">To Date</label>
            <input
              type="date"
              className="form-control"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
            />
          </div>
        </div>
        
        <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
          <button className="btn btn-primary" onClick={handleSearch}>
            <Icon name="search" size={16} />
            Search Records
          </button>
          <button className="btn btn-outline" onClick={clearFilters}>
            <Icon name="x" size={16} />
            Clear Filters
          </button>
          
          <div style={{ marginLeft: 'auto', display: 'flex', gap: '0.5rem' }}>
            <button
              className={`btn ${viewMode === 'cards' ? 'btn-primary' : 'btn-outline'} btn-sm`}
              onClick={() => setViewMode('cards')}
            >
              <Icon name="medical-record" size={14} />
              Cards
            </button>
            <button
              className={`btn ${viewMode === 'table' ? 'btn-primary' : 'btn-outline'} btn-sm`}
              onClick={() => setViewMode('table')}
            >
              <Icon name="bar-chart" size={14} />
              Table
            </button>
          </div>
        </div>
      </InteractiveCard>

      {/* Records Display */}
      {records.length === 0 ? (
        <InteractiveCard>
          <div style={{ textAlign: 'center', padding: '3rem' }}>
            <div style={{ marginBottom: '1rem' }}>
              <Icon 
                name={searchTerm || doctorName || startDate || endDate || recordType !== 'all' ? 'search' : 'medical-record'} 
                size={64} 
                color="var(--color-gray-400)" 
              />
            </div>
            <h3 style={{ color: '#495057', marginBottom: '1rem' }}>
              {searchTerm || doctorName || startDate || endDate || recordType !== 'all'
                ? 'No Records Match Your Search'
                : 'No Health Records Yet'}
            </h3>
            <p style={{ color: '#6c757d', fontSize: '1.1rem', lineHeight: '1.6', marginBottom: '2rem' }}>
              {searchTerm || doctorName || startDate || endDate || recordType !== 'all'
                ? 'We couldn\'t find any health records matching your current search criteria. Try adjusting your filters or search terms to find what you\'re looking for.'
                : user?.role === 'patient' 
                  ? 'Your medical history will appear here once you have consultations with doctors or emergency visits. All your health records, prescriptions, and medical notes will be safely stored and easily accessible.'
                  : 'Patient health records you\'ve created will appear here. Once you start creating medical records for your patients, they will be displayed in this section.'}
            </p>
            
            {(searchTerm || doctorName || startDate || endDate || recordType !== 'all') ? (
              <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center', flexWrap: 'wrap' }}>
                <button className="btn btn-primary" onClick={clearFilters}>
                  <Icon name="x" size={16} />
                  Clear All Filters
                </button>
                <button className="btn btn-outline" onClick={() => setSearchTerm('')}>
                  <Icon name="search" size={16} />
                  Clear Search
                </button>
              </div>
            ) : (
              <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center', flexWrap: 'wrap' }}>
                {user?.role === 'patient' ? (
                  <>
                    <button className="btn btn-primary" onClick={() => window.location.href = '/consultation'}>
                      <Icon name="stethoscope" size={16} />
                      Book Consultation
                    </button>
                    <button className="btn btn-outline" onClick={() => window.location.href = '/emergency'}>
                      <Icon name="emergency" size={16} />
                      Emergency Services
                    </button>
                  </>
                ) : (
                  <button className="btn btn-primary" onClick={() => window.location.href = '/doctor-dashboard'}>
                    <Icon name="user-doctor" size={16} />
                    Go to Dashboard
                  </button>
                )}
              </div>
            )}
          </div>
        </InteractiveCard>
      ) : viewMode === 'cards' ? (
        <div>
          {records.map((record, index) => (
            <InteractiveCard key={`${record.type}-${record.id}`} style={{ marginBottom: '1rem' }}>
              <div className="record-card">
                <div className="record-header">
                  <div className="record-type">
                    <span 
                      className="record-type-badge"
                      style={{ 
                        backgroundColor: getRecordTypeColor(record.type),
                        color: 'white',
                        padding: '0.25rem 0.5rem',
                        borderRadius: '12px',
                        fontSize: '0.8rem',
                        fontWeight: 'bold'
                      }}
                    >
                      {getRecordTypeIcon(record.type)} {record.type.toUpperCase()}
                    </span>
                    <span className="record-date">{formatDate(record.date)}</span>
                  </div>
                  
                  <div className="record-doctor">
                    {user?.role === 'patient' ? (
                      <span>{record.doctor_name || 'Unknown Doctor'} {record.doctor_specialization ? `(${record.doctor_specialization})` : ''}</span>
                    ) : (
                      <span>
                        <Icon name="user-doctor" size={16} style={{ marginRight: 'var(--space-1)' }} />
                        {record.patient_name || 'Unknown Patient'}
                      </span>
                    )}
                  </div>
                </div>
                
                <div className="record-content">
                  <div className="record-summary">
                    <strong>Summary:</strong> {record.summary}
                  </div>
                  
                  {record.symptoms && (
                    <div className="record-detail">
                      <strong>Symptoms:</strong> {record.symptoms}
                    </div>
                  )}
                  
                  {record.diagnosis && (
                    <div className="record-detail">
                      <strong>Diagnosis:</strong> {record.diagnosis}
                    </div>
                  )}
                  
                  {record.prescriptions && (
                    <div className="record-detail">
                      <strong>Prescriptions:</strong>
                      <div className="prescription-box">
                        {record.prescriptions}
                      </div>
                    </div>
                  )}
                  
                  {record.notes && (
                    <div className="record-detail">
                      <strong>Notes:</strong>
                      <div className="notes-box">
                        {record.notes}
                      </div>
                    </div>
                  )}
                  
                  {record.follow_up_date && (
                    <div className="record-detail follow-up">
                      <strong>
                        <Icon name="calendar" size={16} style={{ marginRight: 'var(--space-1)' }} />
                        Follow-up:
                      </strong> {formatDate(record.follow_up_date)}
                    </div>
                  )}
                </div>
                
                <div className="record-actions">
                  <button 
                    className="btn btn-outline btn-sm"
                    onClick={() => setSelectedRecord(record)}
                  >
                    <Icon name="eye" size={14} />
                    View Details
                  </button>
                  <button className="btn btn-outline btn-sm">
                    <Icon name="download" size={14} />
                    Download
                  </button>
                  <button className="btn btn-outline btn-sm">
                    <Icon name="print" size={14} />
                    Print
                  </button>
                </div>
              </div>
            </InteractiveCard>
          ))}
        </div>
      ) : (
        <InteractiveCard>
          <div className="table-responsive">
            <table className="table">
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Type</th>
                  {user?.role === 'patient' ? <th>Doctor</th> : <th>Patient</th>}
                  <th>Summary</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {records.map((record, index) => (
                  <tr key={`${record.type}-${record.id}`}>
                    <td>{formatDate(record.date)}</td>
                    <td>
                      <span 
                        className="badge"
                        style={{ 
                          backgroundColor: getRecordTypeColor(record.type),
                          color: 'white'
                        }}
                      >
                        {getRecordTypeIcon(record.type)} {record.type}
                      </span>
                    </td>
                    <td>
                      {user?.role === 'patient' 
                        ? `Dr. ${record.doctor_name || 'Unknown Doctor'}` 
                        : record.patient_name || 'Unknown Patient'}
                    </td>
                    <td>{record.summary || 'No summary available'}</td>
                    <td>
                      <div style={{ display: 'flex', gap: '0.5rem' }}>
                        <button 
                          className="btn btn-outline btn-sm"
                          onClick={() => setSelectedRecord(record)}
                          title="View Details"
                        >
                          <Icon name="eye" size={14} />
                        </button>
                        <button className="btn btn-outline btn-sm" title="Download">
                          <Icon name="download" size={14} />
                        </button>
                        <button className="btn btn-outline btn-sm" title="Print">
                          <Icon name="print" size={14} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </InteractiveCard>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '1rem', marginTop: '2rem' }}>
          <button
            className="btn btn-outline"
            disabled={currentPage === 1}
            onClick={() => setCurrentPage(currentPage - 1)}
          >
            <Icon name="chevron-left" size={16} />
            Previous
          </button>
          
          <span>
            Page {currentPage} of {totalPages} ({totalRecords} total records)
          </span>
          
          <button
            className="btn btn-outline"
            disabled={currentPage === totalPages}
            onClick={() => setCurrentPage(currentPage + 1)}
          >
            Next
            <Icon name="chevron-right" size={16} />
          </button>
        </div>
      )}

      {/* Export Options */}
      <InteractiveCard style={{ marginTop: '2rem' }}>
        <div className="card-header">
          <h3 style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)' }}>
            <Icon name="download" size={20} color="var(--color-gray-600)" />
            Export Records
          </h3>
          <p>Download your health records for offline access or sharing</p>
        </div>
        <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
          <button 
            className="btn btn-secondary"
            onClick={() => exportRecords('pdf', records)}
            disabled={records.length === 0}
          >
            <Icon name="download" size={16} />
            Export as PDF ({records.length} records)
          </button>
          <button 
            className="btn btn-secondary"
            onClick={() => exportRecords('csv', records)}
            disabled={records.length === 0}
          >
            <Icon name="bar-chart" size={16} />
            Export as CSV ({records.length} records)
          </button>
          <button 
            className="btn btn-secondary"
            onClick={() => exportRecords('json', records)}
            disabled={records.length === 0}
          >
            <Icon name="medical-record" size={16} />
            Export as JSON ({records.length} records)
          </button>
        </div>
      </InteractiveCard>

      {/* Record Detail Modal */}
      {selectedRecord && (
        <div className="modal-overlay" onClick={() => setSelectedRecord(null)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3 style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)' }}>
                {getRecordTypeIcon(selectedRecord.type)} Record Details
              </h3>
              <button 
                className="modal-close"
                onClick={() => setSelectedRecord(null)}
                title="Close"
              >
                <Icon name="x" size={20} />
              </button>
            </div>
            
            <div className="modal-body">
              <div className="record-detail-view">
                <div className="detail-row">
                  <strong>Date:</strong> {formatDate(selectedRecord.date)}
                </div>
                <div className="detail-row">
                  <strong>Type:</strong> {selectedRecord.type}
                </div>
                {user?.role === 'patient' && (
                  <div className="detail-row">
                    <strong>Doctor:</strong> Dr. {selectedRecord.doctor_name} ({selectedRecord.doctor_specialization})
                  </div>
                )}
                {selectedRecord.symptoms && (
                  <div className="detail-row">
                    <strong>Symptoms:</strong> {selectedRecord.symptoms}
                  </div>
                )}
                {selectedRecord.diagnosis && (
                  <div className="detail-row">
                    <strong>Diagnosis:</strong> {selectedRecord.diagnosis}
                  </div>
                )}
                {selectedRecord.prescriptions && (
                  <div className="detail-row">
                    <strong>Prescriptions:</strong>
                    <div className="prescription-detail">{selectedRecord.prescriptions}</div>
                  </div>
                )}
                {selectedRecord.notes && (
                  <div className="detail-row">
                    <strong>Notes:</strong>
                    <div className="notes-detail">{selectedRecord.notes}</div>
                  </div>
                )}
                {selectedRecord.follow_up_date && (
                  <div className="detail-row">
                    <strong>Follow-up Date:</strong> {formatDate(selectedRecord.follow_up_date)}
                  </div>
                )}
              </div>
            </div>
            
            <div className="modal-footer">
              <button className="btn btn-primary">📄 Download PDF</button>
              <button className="btn btn-outline">🖨️ Print</button>
              <button className="btn btn-outline" onClick={() => setSelectedRecord(null)}>
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default HealthRecords;
