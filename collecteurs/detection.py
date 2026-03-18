import mail
from datetime import datetime, timedelta
import psutil as ps
import subprocess as sub
import os

LOCK_FILE = "/home/victor/AMS/collecteurs/alerte.lock"
MAX_CPU = 95
MAX_RAM = 95
MAX_DISK = 97

def alert_condes():
    date_alerte = (datetime.now() + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S")

    cpu_cores = ps.cpu_percent(interval=1, percpu=True)
    ram = ps.virtual_memory().percent
    res = sub.run(["bash", "/home/victor/AMS/collecteurs/diskU.sh"], capture_output=True, text=True)

    alerte_msg = ""

    for i, coeur in enumerate(cpu_cores):
        if coeur > MAX_CPU:
            alerte_msg += f"- CPU Coeur {i} : {coeur}%\n"

    if ram > MAX_RAM:
        alerte_msg += f"- RAM : {ram}%\n"

    for ligne in res.stdout.splitlines():
        if ligne.startswith("/dev/"):
            parts = ligne.split()
            pourcent = float(parts[-2].replace('%', ''))
            mnt = parts[-1]
            if pourcent > MAX_DISK:
                alerte_msg += f"- Disque {mnt} : {pourcent}%\n"

    if alerte_msg:
        if os.path.exists(LOCK_FILE):
            creation_time = os.path.getmtime(LOCK_FILE)
            if datetime.now().timestamp() - creation_time > 3600:
                os.remove(LOCK_FILE)
        if not os.path.exists(LOCK_FILE):
            mail.envoyer_alerte_template(alerte_msg, date_alerte)
            with open(LOCK_FILE, "w") as f:
                f.write(date_alerte)
            print("Alerte envoyé")
        else:
            print("Crise détectée mais alerte déjà envoyée")
    else:
        if os.path.exists(LOCK_FILE):
            os.remove(LOCK_FILE)
            print("Retour à la normale")

def alert_cert(title, link, pub_date):
    mail.envoyer_alerte_template_cert(title, link, pub_date)
    return

if __name__ == "__main__":
    alert_condes()