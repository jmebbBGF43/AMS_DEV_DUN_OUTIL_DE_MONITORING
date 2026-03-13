import pygal as pyg
import sqlite3 as sql

DB_PATH = "/home/victor/AMS/collecteurs/monitoring.db"

def generer_graphiques():
    conn = sql.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT cpu_percent, ram_percent, disk_read_mo, disk_write_mo, disk_occupation_raw, users_list_raw, timestamp FROM metrics ORDER BY timestamp ASC")
    all = cursor.fetchall()
    conn.close()

    if not all:
        print("La base de données est vide.")
        return

    cpu_list = []
    ram_list = []
    diski_list = []
    disko_list = []
    x_axis_list = []
    user_list = []
    disk_dict = {}

    for row in all:
        cpu_val = float(row[0].strip("[]").split(",")[0])
        cpu_list.append(cpu_val)

        ram_list.append(row[1])

        diski_list.append(row[2])
        disko_list.append(row[3])

        x_axis_list.append(row[6][11:16])
        x_labels = []
        total_points = len(x_axis_list)
        intervalle = max(1, total_points // 48)

        for i in range(total_points):
            if i % intervalle == 0:
                x_labels.append(x_axis_list[i])
            else:
                x_labels.append('')

        user = row[5]
        try:
            nb = int(user.split(":")[-1].strip())
            user_list.append(nb)
        except:
            user_list.append(0)

        rapport_disk = row[4]
        for ligne in rapport_disk.splitlines():
            if ligne.startswith("/dev/"):
                parts = ligne.split()
                point_montage = parts[-1]
                pourcentage = float(parts[-2].replace('%', ''))
                if point_montage not in disk_dict:
                    disk_dict[point_montage] = []
                disk_dict[point_montage].append(pourcentage)

    chart_sys = pyg.Line(x_label_rotation=90, y_title='Pourcentage', title = 'Evolution CPU, RAM et Occupation des Partitions')
    chart_sys.x_labels = x_labels
    chart_sys.add('CPU (%)', cpu_list)
    chart_sys.add('RAM (%)', ram_list)
    for mnt, valeurs in disk_dict.items():
        chart_sys.add(mnt, valeurs)
    chart_sys.render_to_file('chart_systeme.svg')

    chart_io = pyg.Line(x_label_rotation=90, y_title='Mo', title = 'Activité Disque (I/O)')
    chart_io.title = 'Activité Disque (I/O)'
    chart_io.x_labels = x_labels
    chart_io.add('Lecture (Mo)', diski_list)
    chart_io.add('Ecriture (Mo)', disko_list)
    chart_io.render_to_file('chart_io.svg')

    chart_disk = pyg.Line(x_label_rotation=90, y_title='Quantité', title = 'Evolution des Utilisateurs')
    chart_disk.title = 'Evolution des Utilisateurs'
    chart_disk.x_labels = x_labels
    chart_disk.add('Utilisateurs', user_list)
    chart_disk.render_to_file('chart_user.svg')

    print("Graphiques générés")


if __name__ == "__main__":
    generer_graphiques()