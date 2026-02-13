import React, { useState } from 'react';
import './Scoreboard.css';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faTrash } from '@fortawesome/free-solid-svg-icons';

const CORRECT_PASSWORD = '1234'; // Change to your password or get from env

const Scoreboard = ({ data, onDelete }) => {
  const [showEmail, setShowEmail] = useState(false);
  const [showDeletePopup, setShowDeletePopup] = useState(false);
  const [showPasswordPopup, setShowPasswordPopup] = useState(false);
  const [password, setPassword] = useState('');
  const [passwordError, setPasswordError] = useState('');
  const [selectedUserId, setSelectedUserId] = useState(null);

  const handleShowClick  = () => {
    setShowPasswordPopup(true);
  };
  const handleHideClick = () => {
    setShowEmail(false);
  }
  const handlePasswordSubmit = (e) => {
    e.preventDefault();
    if (password === CORRECT_PASSWORD) {
      setShowEmail(true);
      setShowPasswordPopup(false);
      setPassword('');
      setPasswordError('');
    } else {
      setPasswordError('Onjuist wachtwoord!');
    }
  };

  const handleDeleteClick = (userId) => {
    setSelectedUserId(userId);
    setShowDeletePopup(true);
  };

  const getSpeedColor = (speed) => {
    if (!speed) return 'bg-gray-200';
    if (speed >= 35) return 'bg-purple-500 text-white';
    if (speed >= 28) return 'bg-green-500 text-white';
    if (speed >= 15) return 'bg-yellow-500';
    return 'bg-red-500 text-white';
  };

  const getCadenceColor = (cadence) => {
    if (!cadence) return 'bg-gray-200';
    if (cadence >= 100) return 'bg-purple-500 text-white';
    if (cadence >= 85) return 'bg-green-500 text-white';
    if (cadence >= 70) return 'bg-yellow-500';
    return 'bg-red-500 text-white';
  };

  const getPowerColor = (power) => {
    if (!power) return 'bg-gray-200';
    if (power >= 300) return 'bg-purple-500 text-white';
    if (power >= 200) return 'bg-green-500 text-white';
    if (power >= 150) return 'bg-yellow-500';
    return 'bg-red-500 text-white';
  };

  const dataArray = Array.isArray(data) ? data : [data];

  return (
    <div className="scoreboard-container">
      <button
        onClick={showEmail ? handleHideClick : handleShowClick}
        style={{ marginBottom: '10px', cursor: 'pointer' }}
        aria-label="Toggle email column"
      >
        {showEmail ? '🙈 Verberg e-mails' : '👁️ Toon e-mails'}
      </button>

      {showPasswordPopup && (
        <div className="modal-overlay" style={{ 
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          backgroundColor: 'rgba(0,0,0,0.5)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000
        }}>
          <div className="modal-container" style={{
            backgroundColor: 'white',
            padding: '25px',
            borderRadius: '8px',
            width: '350px',
            boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
            position: 'relative',
            transform: 'translate(0, -10%)',
            animation: 'modalFadeIn 0.3s ease-out'
          }}>
            <form onSubmit={handlePasswordSubmit}>
              <h5 style={{ 
                marginBottom: '20px',
                textAlign: 'center',
                fontSize: '1.2rem'
              }}>
                Voer wachtwoord in
              </h5>
              <input
                type="password"
                className="form-control"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Wachtwoord"
                style={{ 
                  marginBottom: '15px',
                  padding: '10px',
                  width: '100%'
                }}
                autoFocus
              />
              {passwordError && (
                <div style={{ 
                  color: 'red',
                  marginBottom: '15px',
                  textAlign: 'center',
                  fontSize: '0.9rem'
                }}>
                  {passwordError}
                </div>
              )}
              <div style={{ 
                display: 'flex',
                justifyContent: 'center',
                gap: '15px',
                marginTop: '20px'
              }}>
                <button
                  type="button"
                  className="btn btn-danger"
                  onClick={() => {
                    setShowPasswordPopup(false);
                    setPassword('');
                    setPasswordError('');
                  }}
                  style={{
                    minWidth: '100px'
                  }}
                >
                  Annuleren
                </button>
                <button 
                  type="submit" 
                  className="btn btn-success"
                  style={{
                    minWidth: '100px'
                  }}
                >
                  Bevestigen
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {showDeletePopup && (
        <div className="modal-overlay" style={{ 
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          backgroundColor: 'rgba(0,0,0,0.5)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000
        }}>
          <div className="modal-container" style={{
            backgroundColor: 'white',
            padding: '25px',
            borderRadius: '8px',
            width: '350px',
            boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
            position: 'relative',
            transform: 'translate(0, -10%)',
            animation: 'modalFadeIn 0.3s ease-out'
          }}>
            <form onSubmit={handlePasswordSubmit}>
              <h5 style={{ 
                marginBottom: '20px',
                textAlign: 'center',
                fontSize: '1.2rem'
              }}>
                Ben je zeker, deze actie kan niet worden teruggezet
              </h5>
              <div style={{ 
                display: 'flex',
                justifyContent: 'center',
                gap: '15px',
                marginTop: '20px'
              }}>
                <button
                  type="button"
                  className="btn btn-danger"
                  onClick={() => {
                    setShowDeletePopup(false);
                    setSelectedUserId(null);
                  }}
                  style={{
                    minWidth: '100px'
                  }}
                >
                  Annuleren
                </button>
                <button 
                  type="button" 
                  onClick={() => {
                    onDelete(selectedUserId);
                    setShowDeletePopup(false);
                    setSelectedUserId(null);
                  }}
                  className="btn btn-success"
                  style={{
                    minWidth: '100px'
                  }}
                >
                  Bevestigen
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      <div className="table-responsive">
        <table className="table table-striped table-hover">
          <thead>
            <tr>
              <th>Positie</th>
              <th>Naam</th>
              {showEmail && <th>Email</th>}
              <th>Snelheid</th>
              <th>Candance</th>
              <th>Vermogen</th>
              <th>Acties</th>
            </tr>
          </thead>
          <tbody>
            {dataArray.map((user, index) => (
              <tr key={user.id}>
                <td>{index + 1}</td>
                <td className="user-name">{user.naam}</td>
                {showEmail && <td>{user.email}</td>}
                <td>
                  <div className={`metric-badge ${getSpeedColor(user.gemiddelde_snelheid)}`}>
                    {user.gemiddelde_snelheid?.toFixed(2) ?? '-'} km/h
                  </div>
                </td>
                <td>
                  <div className={`metric-badge ${getCadenceColor(user.gemiddelde_cadence)}`}>
                    {user.gemiddelde_cadence?.toFixed(2) ?? '-'} 
                  </div>
                </td>
                <td>
                  <div className={`metric-badge ${getPowerColor(user.gemiddelde_power)}`}>
                    {user.gemiddelde_power?.toFixed(2) ?? '-'}
                  </div>
                </td>
                <td>
                  <button 
                    className="btn btn-sm"
                    onClick={() => handleDeleteClick(user.id)}
                    aria-label={`Verwijder ${user.naam}`}
                  >
                    <FontAwesomeIcon icon={faTrash} className="trash-icon" />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default Scoreboard;
