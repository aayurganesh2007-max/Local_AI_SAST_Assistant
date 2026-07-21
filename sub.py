import subprocess


def run_backup(path):
    subprocess.call("tar -cvf backup.tar " + path, shell=True)
