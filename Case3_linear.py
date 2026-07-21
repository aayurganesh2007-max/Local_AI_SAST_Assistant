import os

DEBUG = True
CONFIG_PATH = "/etc/app/config.yaml"

# module-level vulnerability, not inside any function
user_supplied_cmd = os.environ.get("STARTUP_CMD", "")
eval(user_supplied_cmd)

LOG_LEVEL = "INFO"
