import subprocess as sub
import psutil as ps
import sqlite3 as sql
import os
import shutil
import mail
from datetime import datetime

DB_PATH = "/home/victor/AMS/collecteurs/monitoring.db"
date = datetime.now()
date_1 = date + timedelta(hours=1)
date = date_1.strftime("%Y-%m-%d %H:%M:%S")

def init_db():
    conn = sql.connect(DB_PATH)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS metrics (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, cpu_percent TEXT, ram_percent REAL, disk_read_mo REAL, disk_write_mo REAL, disk_occupation_raw TEXT, users_list_raw TEXT)")
    conn.commit()
    conn.close()

def save_all(cpu, ram, disk_io, disk_bash, users_bash):
    conn = sql.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO metrics (cpu_percent, ram_percent, disk_read_mo, disk_write_mo, disk_occupation_raw, users_list_raw) VALUES (?, ?, ?, ?, ?, ?)",(str(cpu), ram, disk_io[0], disk_io[1], disk_bash, users_bash))
    c.execute("DELETE FROM metrics WHERE timestamp < datetime('now', '-1 days')")
    conn.commit()
    conn.close()

def get_cpu():
    for i in ps.cpu_percent(interval=1, percpu=True):
        if i > 95:
            mail.envoyer_alerte_template("CPU OVER USED", date)
    return ps.cpu_percent(interval=1, percpu=True)

def get_ram():
    return ps.virtual_memory().percent

def get_disk_io():
    io = ps.disk_io_counters()
    return round(io.read_bytes / (1024 ** 2), 2), round(io.write_bytes / (1024 ** 2), 2)

def get_disk_bash():
    res = sub.run(["bash", "/home/victor/AMS/collecteurs/diskU.sh"], capture_output=True, text=True)
    return res.stdout

def get_users_bash():
    res2 = sub.run(["bash", "/home/victor/AMS/collecteurs/user.sh"], capture_output=True, text=True)
    return res2.stdout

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
cpu_val = get_cpu()
ram_val = get_ram()
io_val = get_disk_io()
disk_report = get_disk_bash()
users_report = get_users_bash()

save_all(cpu_val, ram_val, io_val, disk_report, users_report)

print(f"--- Rapport de collecte ---")
print(f"CPU: {cpu_val}% | RAM: {ram_val}%")
print(f"I/O Disque: Lu {io_val[0]} Mo / Ecrit {io_val[1]} Mo")
print("-------------------------------------------------------")