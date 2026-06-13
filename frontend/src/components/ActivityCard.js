import React from 'react';
import './ActivityCard.css';

function ActivityCard({ activity }) {
  return (
    <div className="activity-card">
      <div className="card-header">
        <h3>{activity.name}</h3>
        {activity.distance_miles && (
          <span className="distance-badge">
            📍 {activity.distance_miles} mi
          </span>
        )}
      </div>

      <div className="card-body">
        {activity.description && (
          <p className="description">{activity.description}</p>
        )}

        <div className="details">
          {activity.age_range && (
            <div className="detail-item">
              <span className="label">👥 Age:</span>
              <span className="value">{activity.age_range}</span>
            </div>
          )}

          {activity.date && (
            <div className="detail-item">
              <span className="label">📅 Date:</span>
              <span className="value">{activity.date}</span>
            </div>
          )}

          {activity.cost && (
            <div className="detail-item">
              <span className="label">💰 Cost:</span>
              <span className="value">{activity.cost}</span>
            </div>
          )}

          {activity.address && (
            <div className="detail-item">
              <span className="label">📮 Address:</span>
              <span className="value">{activity.address}</span>
            </div>
          )}
        </div>
      </div>

      <div className="card-footer">
        <a
          href={activity.link}
          target="_blank"
          rel="noopener noreferrer"
          className="learn-more-button"
        >
          Learn More →
        </a>
      </div>
    </div>
  );
}

export default ActivityCard;
