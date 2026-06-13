import React, { useState } from 'react';
import './SearchForm.css';

function SearchForm({ onSearch, loading }) {
  const [formData, setFormData] = useState({
    zip_code: '',
    radius_miles: 10,
    age_range: '',
    activity_type: '',
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: name === 'radius_miles' ? parseInt(value) : value,
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();

    if (!formData.zip_code.trim()) {
      alert('Please enter a zip code');
      return;
    }

    onSearch(formData);
  };

  return (
    <form className="search-form" onSubmit={handleSubmit}>
      <h2>Search for Activities</h2>

      <div className="form-group">
        <label htmlFor="zip_code">
          Zip Code <span className="required">*</span>
        </label>
        <input
          type="text"
          id="zip_code"
          name="zip_code"
          value={formData.zip_code}
          onChange={handleChange}
          placeholder="e.g., 94102"
          maxLength="5"
          disabled={loading}
        />
      </div>

      <div className="form-row">
        <div className="form-group">
          <label htmlFor="radius_miles">Search Radius (miles)</label>
          <input
            type="number"
            id="radius_miles"
            name="radius_miles"
            value={formData.radius_miles}
            onChange={handleChange}
            min="1"
            max="100"
            disabled={loading}
          />
        </div>

        <div className="form-group">
          <label htmlFor="age_range">Child's Age (optional)</label>
          <input
            type="text"
            id="age_range"
            name="age_range"
            value={formData.age_range}
            onChange={handleChange}
            placeholder="e.g., ages 5-8"
            disabled={loading}
          />
        </div>
      </div>

      <div className="form-group">
        <label htmlFor="activity_type">Activity Type (optional)</label>
        <select
          id="activity_type"
          name="activity_type"
          value={formData.activity_type}
          onChange={handleChange}
          disabled={loading}
        >
          <option value="">Any Activity</option>
          <option value="summer camps">Summer Camps</option>
          <option value="sports">Sports</option>
          <option value="arts">Arts & Crafts</option>
          <option value="STEM">STEM</option>
          <option value="music">Music</option>
          <option value="dance">Dance</option>
          <option value="coding">Coding</option>
        </select>
      </div>

      <button type="submit" disabled={loading} className="submit-button">
        {loading ? 'Searching...' : 'Find Activities'}
      </button>
    </form>
  );
}

export default SearchForm;
