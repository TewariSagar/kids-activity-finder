import React, { useState } from 'react';
import SearchForm from './components/SearchForm';
import ResultsDisplay from './components/ResultsDisplay';
import './App.css';

function App() {
  const [activities, setActivities] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [searchInfo, setSearchInfo] = useState(null);

  const handleSearch = async (formData) => {
    setLoading(true);
    setError(null);
    setActivities([]);

    try {
      const response = await fetch(
        `${process.env.REACT_APP_API_URL || 'http://localhost:8000'}/search`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(formData),
        }
      );

      if (!response.ok) {
        throw new Error(`Search failed: ${response.statusText}`);
      }

      const data = await response.json();
      setActivities(data.activities);
      setSearchInfo({
        location: data.location,
        zipCode: data.zip_code,
        totalFound: data.total_found,
      });
    } catch (err) {
      setError(err.message);
      console.error('Search error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="header">
        <h1>🎯 Kids Activity Finder</h1>
        <p>Find local kids activities, camps, and events near you</p>
      </header>

      <main className="main">
        <SearchForm onSearch={handleSearch} loading={loading} />

        {error && (
          <div className="error-message">
            <p>❌ Error: {error}</p>
          </div>
        )}

        {loading && (
          <div className="loading">
            <p>🔍 Searching for activities...</p>
          </div>
        )}

        {searchInfo && !loading && (
          <div className="search-info">
            <p>
              Found <strong>{searchInfo.totalFound}</strong> activities near{' '}
              <strong>{searchInfo.location}</strong>
            </p>
          </div>
        )}

        {activities.length > 0 && !loading && (
          <ResultsDisplay activities={activities} />
        )}

        {activities.length === 0 && !loading && searchInfo && (
          <div className="no-results">
            <p>No activities found. Try adjusting your search criteria.</p>
          </div>
        )}
      </main>

      <footer className="footer">
        <p>Built with ❤️ using React, FastAPI, and Claude AI</p>
      </footer>
    </div>
  );
}

export default App;
