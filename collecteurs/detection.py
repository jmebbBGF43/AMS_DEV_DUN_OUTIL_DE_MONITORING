import mail
from datetime import datetime, timedelta
import os
import sqlite3 as sql

DB_PATH = "/home/victor/AMS/collecteurs/monitoring.db"
LOCK_PATH = "/home/victor/AMS/collecteurs/locks/"
MAX_CPU = 95
MAX_RAM = 95
MAX_DISK = 97

os.makedirs(LOCK_PATH, exist_ok=True)

def alert_condes():
    date_alerte = (datetime.now() + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S")
    conn = sql.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT DISTINCT hostname FROM metrics")
    hostlist = cursor.fetchall()

    for (host,) in hostlist:
        cursor.execute("""
            SELECT cpu_percent, ram_percent, disk_occupation_raw 
            FROM metrics WHERE hostname = ? 
            ORDER BY timestamp DESC LIMIT 1
        """, (host,))
        row = cursor.fetchone()

        if not row: continue

        cpu_raw, ram, disk_raw = row
        alerte_msg = ""

        cpu_list = [float(x.strip()) for x in cpu_raw.strip('[]').split(',')]
        for i, val in enumerate(cpu_list):
            if val > MAX_CPU:
                alerte_msg += f"- CPU Coeur {i} : {val}%\n"

        if ram > MAX_RAM:
            alerte_msg += f"- RAM : {ram}%\n"

        for ligne in disk_raw.splitlines():
            if ligne.startswith("/dev/"):
                parts = ligne.split()
                pourcent = float(parts[-2].replace('%', ''))
                if pourcent > MAX_DISK:
                    alerte_msg += f"- Disque {parts[-1]} : {pourcent}%\n"

        lock_path = os.path.join(LOCK_FOLDER, f"{host}.lock")

        if alerte_msg:
            msg = f"Machine: {host}\n" + alerte_msg
            send = False

            if os.path.exists(lock_path):
                if datetime.now().timestamp() - os.path.getmtime(lock_path) > 3600:
                    send = True
            else:
                send = True

            if send:
                mail.envoyer_alerte_template(msg, date_alerte)
                with open(lock_path, "w") as f:
                    f.write(date_alerte)
                print(f"Alerte envoyée pour {host}")
        else:
            if os.path.exists(lock_path):
                os.remove(lock_path)
                print(f"Retour à la normale pour {host}")

    conn.close()