from flask_socketio import SocketIO
from flask import Flask, render_template
import var
import payload
import hardware
import config

app = Flask(__name__)
websocket = SocketIO(app, cors_allowed_origins="*")

def emit(channel, payload):
    websocket.emit(channel, payload)

def updateConfiguration():
    print("emit update configuration")
    websocket.emit('update_configuration', {
        'error': False,
        'error_heading': '',
        'error_message': '',
        'payload_count': len(var.configuration['payloads']),
        'payloads': var.configuration['payloads']
    })

def updatePayloadStatusLabel(targetBtn, label):
    print(f"emit update payload status label: {targetBtn} - {label}")
    if var.showStarted.is_set():
        for btn in range(1, len(var.configuration['payloads']) + 1):
            if btn < targetBtn:
                if label.find(var.payloadFiringNowLabel) == -1:
                    websocket.emit('update_payload_status_label', {"id": btn, "status": var.payloadFiringCompleteLabel})
                else:
                    websocket.emit('update_payload_status_label', {"id": btn, "status": var.payloadFiringCompleteAssumptionLabel})
            elif btn == targetBtn:
                websocket.emit('update_payload_status_label', {"id": btn, "status": label})
            elif btn > targetBtn:
                websocket.emit('update_payload_status_label', {"id": btn, "status": var.payloadFiringWaitingLabel})
            else:
                print(f"update payload status: unknown button: {btn}")
    else:
        websocket.emit('update_payload_status_label', {"id": targetBtn, "status": label})

def updateShowMode():
    print("emit update show mode")
    websocket.emit('update_show_mode', {'show_mode': True})

def updateShowStatus():
    print("emit update show status")
    websocket.emit('update_show_status', {'show_status':var.showStarted.is_set()})

@app.route('/')
def handle_index():
    return render_template('index.html')

@app.route('/configuration')
def handle_configuration():
    return render_template('configuration.html')

@websocket.on('request_configuration')
def handle_request_configuration():
    updateConfiguration()

@websocket.on('connect')
def handle_connect(request):
    print('client connected')

@websocket.on('toggle_show_mode')
def handle_toggle_show_mode():
    pass

@websocket.on('request_show_mode')
def handle_show_mode():
    updateShowMode()

@websocket.on('request_show_status')
def handle_show_status():
    updateShowStatus()

@websocket.on('request_buttons')
def handle_request_buttons():
    print("emit update buttons")
    websocket.emit ('update_buttons', config.getButtons())

@websocket.on('request_status')
def handle_request_status():
    print("emit update hardware status")
    hardware.updateStatus()

@websocket.on('button_pressed')
def handle_button_pressed(payload):
    print(f"button pressed: {payload['id']}")
    hardware.buttonPressed(payload['id'], var.payloadFiringNowLabel, discrete=True)

@websocket.on('write_configuration')
def handle_update_configuration(configuration):
    print(f"received configuration update")
    if configuration:
        config.saveConfig(configuration)
        var.configuration = configuration
        updateConfiguration()