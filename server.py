from flask_socketio import SocketIO, emit
from flask import Flask, render_template
import var
import payload
import hardware

app = Flask(__name__)
websocket = SocketIO(app)

def emit(channel, payload):
    websocket.emit(channel, payload)

def updateButtonLabel(button, label):
    with var.objectLock:
        var.discreteTriggerBtns[button]['label'] = label

    websocket.emit('update_button', {button : var.discreteTriggerBtns[button] })

def updateShowMode():
    websocket.emit('update_show_mode', {'show_mode': var.relayPayloadMode})

def updateShowStatus():
    websocket.emit('update_show_status', {'show_status':var.showStarted.is_set()})

@app.route('/')
def handle_index():
    return render_template('index.html')

@websocket.on('connect')
def handle_connect(request):
    print('client connected')

@websocket.on('toggle_show_mode')
def handle_toggle_show_mode():
    if not var.showStarted.is_set():
        with var.objectLock:
            var.relayPayloadMode = not var.relayPayloadMode
        payload.configurePayloadMode()
        updateShowMode()

@websocket.on('request_show_mode')
def handle_show_mode():
    updateShowMode()

@websocket.on('request_show_status')
def handle_show_status():
    updateShowStatus()

@websocket.on('request_buttons')
def handle_request_buttons():
    websocket.emit ('update_buttons', var.discreteTriggerBtns)

@websocket.on('request_status')
def handle_request_status():
    hardware.updateStatus()

@websocket.on('button_pressed')
def handle_button_pressed(payload):
    print(f"button pressed: {payload['id']}")
    hardware.buttonPressed(payload['id'], discrete=True)