#!/usr/bin/env python3
import json
import requests

with open('testjwt.txt', 'r') as f:
    jwt = f.read().rstrip('\n')

# Use either testnet or prod app2 network.
url = "https://api.hostcmd.uvoo.io/app2-testnet/"
url = "https://api.hostcmd.uvoo.io/app2/"

headers = {
    'content-type': 'application/json',
    'Authorization': f'Bearer {jwt}'
}

data = {
    "jsonrpc": "1.0", "id": "app2test",
    "method": "estimatesmartfee", "params": {"conf_target": 6}
}

data = {
    "jsonrpc": "1.0", "id": "app2test",
    "method": "getnetworkinfo", "params": []
}

data = json.dumps(data)
r = requests.post(url, data=data, headers=headers)

print(r.status_code)
print(r.text)
print(r.headers)
