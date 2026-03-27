import sqlite3 as sql
import os
import shutil
from datetime import datetime
import collecteur as col
import json
import subprocess as sub

DB_PATH = "/home/victor/AMS/collecteurs/monitoring.db"
HYSTORY_LENGHT = 1

def init_db():
    conn = sql.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT, 
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, 
            cpu_percent TEXT, 
            ram_percent REAL, 
            disk_read_mo REAL, 
            disk_write_mo REAL, 
            disk_occupation_raw TEXT, 
            users_list_raw TEXT,
            hostname TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_all(cpu, ram, disk_io, disk_bash, users_bash, hostname):
    conn = sql.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO metrics (cpu_percent, ram_percent, disk_read_mo, disk_write_mo, disk_occupation_raw, users_list_raw, hostname) VALUES (?, ?, ?, ?, ?, ?, ?)",(str(cpu), ram, disk_io[0], disk_io[1], disk_bash, users_bash, hostname))
    c.execute(f"DELETE FROM metrics WHERE timestamp < datetime('now', '-{HYSTORY_LENGHT} days')")
    conn.commit()
    conn.close()

# python3 -c "import collecteur; collecteur.save_point('avant_maj')"
def save_point(name=None):
    source = "/home/victor/AMS/collecteurs/monitoring.db"
    if name:
        dest_name = f"/home/victor/AMS/collecteurs/{name}.db"
    else:
        date_str = datetime.now().strftime("%Y-%m-%d_%H-%M")
        dest_name = f"/home/victor/AMS/collecteurs/backup_{date_str}.db"
    try:
        if os.path.exists(source):
            shutil.copy2(source, dest_name)
            print(f"Sauvegarde effectué : {dest_name}")
        else:
            print("Erreur : La base de données n'existe pas encore.")
    except Exception as e:
        print(f"Erreur lors de la sauvegarde : {e}")

# python3 -c "import collecteur; collecteur.restore_point('avant_maj')"
def restore_point(backup_name):
    source = f"/home/victor/AMS/collecteurs/{backup_name}.db"
    dest = "/home/victor/AMS/collecteurs/monitoring.db"

    if os.path.exists(source):
        shutil.copy2(source, dest)
        print(f"Restauration réussie depuis {backup_name}")
    else:
        print("Fichier de sauvegarde introuvable.")


IP_LIST = ["192.168.56.102", "192.168.56.101"] 


def collect_remote_data(ip):
    if ip == "192.168.56.102":
        user = "victor"
    else:
        user = "victor2"
    path = f"/home/{user}/AMS/collecteurs/export.py"
    try:
        cmd = ["ssh", f"{user}@{ip}", f"python3 {path}"]
        result = sub.run(cmd, capture_output=True, text=True, timeout=15)

        if result.returncode == 0:
            return json.loads(result.stdout)
        else:
            print(f"Erreur SSH sur {ip}: {result.stderr}")
    except Exception as e:
        print(f"Impossible de contacter {ip}: {e}")
    return None

init_db()

for ip in IP_LIST:
    print(f"Collecte sur {ip}")
    if ip == "192.168.56.102":
        data = {
            "cpu": col.get_cpu(),
            "ram": col.get_ram(),
            "disk_io": col.get_disk_io(),
            "disk_bash": col.get_disk_bash(),
            "users_bash": col.get_users_bash(),
            "hostname": col.get_host()
        }
    else:
        data = collect_remote_data(ip)

    if data:
        save_all(
            data["cpu"],
            data["ram"],
            data["disk_io"],
            data["disk_bash"],
            data["users_bash"],
            data["hostname"]
        )
        print(f"Données de {data['hostname']} enregistrées.")
        print(f"--- Rapport de collecte {data['hostname']} ---")
        print(f"CPU: {data['cpu']}% | RAM: {data['ram']}%")
        print(f"I/O Disque: Lu {data['disk_io'][0]} Mo / Ecrit {data['disk_io'][1]} Mo")
        print("-------------------------------------------------------")
