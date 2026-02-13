import React, { useState, useEffect, useCallback } from 'react';
import Scoreboard from './components/Scoreboard';
import ResultsService from './api/results_service';
import './App.css';
import 'bootstrap/dist/css/bootstrap.min.css';

function App() {
  const [allScores, setAllScores] = useState([]);
  const [filteredScores, setFilteredScores] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [showPopup, setShowPopup] = useState(false);
  const [showFormPopup, setShowFormPopup] = useState(false);
  const [selectedDate, setSelectedDate] = useState(getCurrentDateString());
  const [showAllData, setShowAllData] = useState(false);

  function getCurrentDateString() {
    const today = new Date();
    return today.toISOString().split('T')[0];
  }

  const fetchData = useCallback(async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await ResultsService.getAll();
      
      if (!response || !response.data) {
        throw new Error('No data received from server');
      }
      
      if (!Array.isArray(response.data)) {
        throw new Error('Expected array but received: ' + typeof response.data);
      }
      
      setAllScores(response.data);
    } catch (err) {
      console.error('Error fetching data:', err);
      setError(err.message || 'Er is een fout opgetreden bij het ophalen van de gegevens');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  useEffect(() => {
    if (allScores.length > 0) {
      setFilteredScores(
        showAllData 
          ? allScores 
          : allScores.filter(score => {
              const scoreDate = new Date(score.datum).toISOString().split('T')[0];
              return scoreDate === selectedDate;
            })
      );
    }
  }, [selectedDate, allScores, showAllData]);

  const handleNameChange = (e) => setName(e.target.value.trim());
  const handleEmailChange = (e) => setEmail(e.target.value.trim());
  const handleDateChange = (e) => setSelectedDate(e.target.value);
  const resetToToday = () => setSelectedDate(getCurrentDateString());
  const displayFormPopup = () => setShowFormPopup(true);

  const handleNameSubmit = async (e) => {
    e.preventDefault();
    
    if (!name || !email) {
      alert('Vul alstublieft alle velden in');
      return;
    }

    if (!email.match(/^[^\s@]+@[^\s@]+\.[^\s@]+$/)) {
      alert('Vul een geldig emailadres in');
      return;
    }

    setLoading(true);
    
    try {
      const response = await fetch('http://rollentrainer.local:5000/api/naam', {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          'Accept': 'application/json'
        },
        body: JSON.stringify({ naam: name, email: email }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      setShowPopup(true);
      setShowFormPopup(false);
      setName('');
      setEmail('');
      
      setTimeout(() => setShowPopup(false), 3000);
      setTimeout(() => fetchData(), 40000);
    } catch (error) {
      alert('Er is een fout opgetreden: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  const handleToggleView = () => setShowAllData(!showAllData);

  const handleDelete = async (id) => {
    setLoading(true);
    try {
      await ResultsService.delete(id);
      await fetchData(); // Refresh the data
    } catch (error) {
      setError('Fout bij het verwijderen: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="d-flex justify-content-center align-items-center min-vh-100">
        <div className="spinner-border text-primary" role="status">
          <span className="visually-hidden">Loading...</span>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="alert alert-danger mt-5 mx-auto" style={{ maxWidth: '600px' }}>
        <h4 className="alert-heading">Error</h4>
        <p>{error}</p>
        <hr />
        <button className="btn btn-outline-danger" onClick={fetchData}>
          Probeer opnieuw
        </button>
      </div>
    );
  }

  return (
    <div className="container mt-4">
      <h1 className="text-center mb-4">Scoreboard</h1>

      <div className="text-center mb-4">
        <button 
          className="btn btn-success m-2" 
          onClick={displayFormPopup}
          disabled={loading}
        >
          Start
        </button>
      </div>

      {showFormPopup && (
        <div className="modal d-block" tabIndex="-1" style={{ backgroundColor: 'rgba(0,0,0,0.5)' }}>
          <div className="modal-dialog modal-dialog-centered">
            <div className="modal-content">
              <form onSubmit={handleNameSubmit} noValidate>
                <div className="modal-header">
                  <h5 className="modal-title">Voer je naam en email in</h5>
                  <button 
                    type="button" 
                    className="btn-close" 
                    onClick={() => setShowFormPopup(false)}
                    aria-label="Close"
                  ></button>
                </div>
                <div className="modal-body">
                  <div className="mb-3">
                    <input
                      type="text"
                      className="form-control"
                      placeholder="Je naam"
                      value={name}
                      onChange={handleNameChange}
                      required
                      minLength={2}
                    />
                  </div>
                  <div className="mb-3">
                    <input
                      type="email"
                      className="form-control"
                      placeholder="Je email"
                      value={email}
                      onChange={handleEmailChange}
                      required
                    />
                  </div>
                </div>
                <div className="modal-footer">
                  <button 
                    type="submit" 
                    className="btn btn-success"
                    disabled={loading}
                  >
                    {loading ? 'Bezig...' : 'Verstuur'}
                  </button>
                  <button 
                    type="button" 
                    className="btn btn-danger" 
                    onClick={() => setShowFormPopup(false)}
                  >
                    Sluit
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}

      <div className="d-flex justify-content-center align-items-center gap-2 mb-4">
        {!showAllData && (
          <>
            <label htmlFor="date-filter" className="form-label me-2">
              Filter op datum:
            </label>
            <input
              id="date-filter"
              type="date"
              className="form-control"
              value={selectedDate}
              onChange={handleDateChange}
              style={{ maxWidth: '200px' }}
            />
            <button className="btn btn-primary" onClick={resetToToday}>
              Vandaag
            </button>
          </>
        )}
        <button className="btn btn-secondary"  onClick={handleToggleView}>
          {showAllData ? 'Filteren op datum' : 'Alles'}
        </button>
      </div>

      {showPopup && (
        <div 
          className="alert alert-success text-center position-fixed top-0 start-50 translate-middle-x mt-4"
          style={{ zIndex: 1050 }}
        >
          Start met trappen
        </div>
      )}

      {filteredScores.length === 0 ? (
        <div className="alert alert-info text-center">
          {showAllData ? 'Geen resultaten gevonden' : `Geen resultaten gevonden voor ${selectedDate}`}
        </div>
      ) : (
        <div className="text-center">
          <Scoreboard data={filteredScores} onDelete={handleDelete} />
          <p className="text-muted mt-2">
            {showAllData ? 'Alle resultaten' : `Toon resultaten voor: ${selectedDate}`}
          </p>
        </div>
      )}
    </div>
  );
}

export default App;
