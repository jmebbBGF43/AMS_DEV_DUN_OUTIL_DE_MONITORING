import collecteur as col
import json

def export_data():
    data = {
        "cpu": col.get_cpu(),
        "ram": col.get_ram(),
        "disk_io": col.get_disk_io(),
        "disk_bash": col.get_disk_bash(),
        "users_bash": col.get_users_bash(),
        "hostname": col.get_host()
    }
    print(json.dumps(data))

if __name__ == "__main__":
    export_data()