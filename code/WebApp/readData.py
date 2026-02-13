import sqlite3

def bekijk_resultaten():
    conn = sqlite3.connect('trainer.db')
    c = conn.cursor()
    c.execute('SELECT * FROM resultaten')
    resultaten = c.fetchall()
    conn.close()

    if resultaten:
        print("Opgeslagen resultaten:")
        for r in resultaten:
            # Assuming the columns are in this order:
            # id, naam, gemiddelde_snelheid, gemiddelde_cadence, gemiddelde_power, (optional: datum)
            id_, naam, snelheid, cadence, power = r[:5]

            print(f"ID: {id_}, Naam: {naam}, Gemiddelde snelheid: {snelheid:.2f} km/h, "
                  f"Gemiddelde cadence: {cadence:.0f} rpm, Gemiddelde power: {power:.0f} W")
    else:
        print("Geen resultaten gevonden.")

if __name__ == '__main__':
    bekijk_resultaten()
