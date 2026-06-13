import React from 'react';
import ActivityCard from './ActivityCard';
import './ResultsDisplay.css';

function ResultsDisplay({ activities }) {
  return (
    <div className="results-display">
      <h2>Activities Found ({activities.length})</h2>
      <div className="activities-grid">
        {activities.map((activity, index) => (
          <ActivityCard key={index} activity={activity} />
        ))}
      </div>
    </div>
  );
}

export default ResultsDisplay;
