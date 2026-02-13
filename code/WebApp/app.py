from flask import Flask, request, jsonify
import sqlite3
from flask_cors import CORS
import subprocess
from flask import request, jsonify
import sqlite3
from influxdb import InfluxDBClient
from datetime import datetime, timedelta
import numpy as np
import time
import threading

app = Flask(__name__)
CORS(app)

def init_db():
    conn = sqlite3.connect('trainer.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS temp_naam (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            naam TEXT,
            email TEXT
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS resultaten (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            naam TEXT,
            email TEXT,
            gemiddelde_snelheid REAL,
            gemiddelde_cadence REAL,
            gemiddelde_power REAL,
            datum TEXT DEFAULT (datetime('now', 'localtime'))
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/api/naam', methods=['POST'])
def save_naam():
    print("Request received")
    data = request.get_json()
    print("JSON data parsed:", data)

    if not data or 'naam' not in data or 'email' not in data:
        print("Invalid data")
        return jsonify({'error': 'Naam en email zijn verplicht'}), 400

    naam = data['naam']
    email = data['email']
    print(f"Storing naam: {naam}, email: {email}")

    conn = sqlite3.connect('trainer.db')
    c = conn.cursor()
    c.execute('DELETE FROM temp_naam')
    c.execute('INSERT INTO temp_naam (naam, email) VALUES (?, ?)', (naam, email))
    conn.commit()
    conn.close()
    print("Naam en email opgeslagen in DB")

    try:
        subprocess.Popen(['sudo', '/usr/bin/python3', '/home/orangepi/RollenTrainer/WebApp/saveToDB.py'])
        print('Program started')
    except Exception as e:
        print(f'Error starting program: {e}')
        return jsonify({'error': f'Kon programma niet starten: {str(e)}'}), 500

    return jsonify({'message': f'Naam "{naam}" en email opgeslagen, sessie gestart.'}), 200

@app.route('/api/resultaten/<int:id>', methods=['DELETE'])
def delete_resultaat(id):
    try:
        conn = sqlite3.connect('trainer.db')
        c = conn.cursor()
        c.execute('DELETE FROM resultaten WHERE id = ?', (id,))
        conn.commit()
        changes = c.rowcount
        conn.close()

        if changes == 0:
            return jsonify({'error': f'Geen resultaat gevonden met id {id}'}), 404

        return jsonify({'message': f'Resultaat met id {id} verwijderd'}), 200
    except Exception as e:
        return jsonify({'error': f'Fout bij verwijderen: {str(e)}'}), 500

@app.route('/api/resultaten', methods=['GET'])
def get_resultaten():
    conn = sqlite3.connect('trainer.db')
    c = conn.cursor()
    c.execute('''
        SELECT id, naam, email, gemiddelde_snelheid, gemiddelde_cadence, gemiddelde_power, datum
        FROM resultaten
        ORDER BY gemiddelde_snelheid DESC
    ''')
    rows = c.fetchall()
    conn.close()

    resultaten_list = [
        {
            "id": row[0],
            "naam": row[1],
            "email": row[2],
            "gemiddelde_snelheid": row[3],
            "gemiddelde_cadence": row[4],
            "gemiddelde_power": row[5],
            "datum": row[6]
        }
        for row in rows
    ]

    return jsonify(resultaten_list), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)