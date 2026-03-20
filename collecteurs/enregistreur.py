import sqlite3 as sql
import os
import shutil
from datetime import datetime
import collecteur as col

DB_PATH = "monitoring.db"
HYSTORY_LENGHT = 1
IP_LIST = ["10.0.2.2"]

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


init_db()
for ip in IP_LIST:
    cpu_val = col.get_cpu()
    ram_val = col.get_ram()
    io_val = col.get_disk_io()
    disk_report = col.get_disk_bash()
    users_report = col.get_users_bash()
    host = col.get_host()
    save_all(cpu_val, ram_val, io_val, disk_report, users_report, host)

    print(f"--- Rapport de collecte {host} ---")
    print(f"CPU: {cpu_val}% | RAM: {ram_val}%")
    print(f"I/O Disque: Lu {io_val[0]} Mo / Ecrit {io_val[1]} Mo")
    print("-------------------------------------------------------")
