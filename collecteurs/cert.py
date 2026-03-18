import requests as req
import xml.etree.ElementTree as ET
import sqlite3 as sql
import detection


def get_cert_alert():
    url = "https://www.cert.ssi.gouv.fr/alerte/feed/"
    try:
        response = req.get(url, timeout=10)
        if response.status_code == 200:
            root = ET.fromstring(response.content)
            last = root.find(".//item")
            title = last.find("title").text
            link = last.find("link").text
            pub_date = last.find("pubDate").text

            return title, link, pub_date
    except Exception as e:
        print(f"Erreur CERT : {e}")
    return None


def save_cert_to_db(alert_data):
    if alert_data:
        conn = sql.connect("/home/victor/AMS/collecteurs/monitoring.db")
        c = conn.cursor()
        c.execute("CREATE TABLE IF NOT EXISTS cert_alerts (id INTEGER PRIMARY KEY AUTOINCREMENT, date DATETIME DEFAULT CURRENT_TIMESTAMP, title TEXT, link TEXT, alert_date TEXT)")
        c.execute("SELECT title FROM cert_alerts ORDER BY date DESC LIMIT 1")
        last_saved = c.fetchone()

        if not last_saved or last_saved[0] != alert_data[0]:
            detection.alert_cert(alert_data[0], alert_data[1], alert_data[2])
            c.execute("INSERT INTO cert_alerts (title, link, alert_date) VALUES (?, ?, ?)", alert_data)
            print(f"Nouvelle alerte CERT enregistré : {alert_data[0]}")
        conn.commit()
        conn.close()

data = get_cert_alert()
save_cert_to_db(data)
