from flask import Flask, request
import json
from datetime import datetime

app = Flask(__name__)

DB_FILE = "keys.json"


def load_keys():

    with open(DB_FILE, "r") as f:
        return json.load(f)


def save_keys(data):

    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)


@app.route('/')
def home():

    return "IOS SONU FF API RUNNING"


@app.route('/check')
def check_key():

    key = request.args.get('key')
    device = request.args.get('device')

    data = load_keys()

    if key not in data:
        return "INVALID"

    info = data[key]

    if info['status'] != 'active':
        return "BLOCKED"

    expiry = datetime.fromisoformat(info['expiry'])

    if datetime.now() > expiry:
        return "EXPIRED"

    limit = info['device_limit']

    if limit == "1 DEVICE":

        max_devices = 1

    elif limit == "2 DEVICES":

        max_devices = 2

    else:

        max_devices = 999999

    if device not in info['used_devices']:

        if len(info['used_devices']) >= max_devices:
            return "DEVICE LIMIT REACHED"

        info['used_devices'].append(device)

        save_keys(data)

    return "VALID"


app.run(
    host="0.0.0.0",
    port=5000
)
