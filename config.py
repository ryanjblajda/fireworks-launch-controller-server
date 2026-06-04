import var
import json
import os

def loadConfig():
    global configuration

    file = open('config.json', 'r')
    data = file.read()
    file.close()

    return json.loads(data)

def saveConfig(new):
    try:
        file = open('config.json', 'w')
        file.write(json.dumps(new, indent=4))
        file.close()
    except Exception as e:
        print(f"error saving configuration: {e}")

def getButtons():
    buttons = {}
    try:
        for i in range(0, len(var.configuration['payloads'])):
            buttons[i] = {
                'name': var.configuration['payloads'][i]['name'],
                'status': var.payloadFiringWaitingLabel,
                'btn_content': var.fireNow,
            }
    except KeyError as msg:
        print(f'error getting config for buttons: {msg}')
    return buttons