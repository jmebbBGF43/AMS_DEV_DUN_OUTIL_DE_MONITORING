import subprocess as sub
import psutil as ps

def get_cpu():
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

def get_host():
    res = sub.run(["bash", "/home/victor/AMS/collecteurs/host.sh"], capture_output=True, text=True)
    return res.stdout.strip()


