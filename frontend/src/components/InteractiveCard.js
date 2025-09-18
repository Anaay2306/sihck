import React from 'react';
import './InteractiveCard.css';

const InteractiveCard = ({ 
  title, 
  value, 
  confidence, 
  interactive, 
  children, 
  className = '', 
  style = {},
  onClick 
}) => {
    const getRiskColor = (riskLevel) => {
        switch (riskLevel?.toLowerCase()) {
            case 'critical': return 'var(--color-error)';
            case 'high': return 'var(--color-warning)';
            case 'moderate': return '#f59e0b';
            case 'low': return 'var(--color-success)';
            default: return 'var(--color-gray-400)';
        }
    };

    const riskColor = getRiskColor(value);

    // If children are provided, render as a generic card container
    if (children) {
        return (
            <div 
                className={`clean-card ${interactive ? 'interactive' : ''} ${className}`}
                style={style}
                onClick={onClick}
            >
                {children}
            </div>
        );
    }

    // Original card functionality for backward compatibility
    return (
        <div 
            className={`clean-card ${interactive ? 'interactive' : ''} ${className}`}
            style={style}
            onClick={onClick}
        >
            <div className="card-content">
                {title && <h3 className="card-title">{title}</h3>}
                {value && (
                    <div className="card-value" style={{ color: riskColor }}>
                        {value}
                    </div>
                )}
                {confidence && (
                    <div className="card-confidence">
                        Confidence: {Math.round(confidence * 100)}%
                    </div>
                )}
            </div>
        </div>
    );
};

export default InteractiveCard;
