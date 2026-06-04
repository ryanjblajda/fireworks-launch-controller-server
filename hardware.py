import payload
import time
import server
import var
import config

try:
    import RPi.GPIO as gpio # type: ignore
except (RuntimeError, ModuleNotFoundError):
    import fake_rpigpio.utils as gpio # type: ignore
    gpio.install()

armedLED = 24
showStartButton = 25
armedSwitch = 8

def cleanup():
    gpio.cleanup()

def buttonPressed(id, message=None, discrete=False):
    if var.status['armed']['state']:
        if type(id) != int:
            print(f'buttonPressed expected int id, got {type(id)}')
            return

        pin = payload.pins[id - 1] if id - 1 < len(payload.pins) else None

        if pin:
            with var.objectLock:
                var.showStatus[var.currentPayloadKey] = id
                var.showStatus[var.currentCountdownKey] = var.configuration['payloads'][id - 1]['fire_time']   
                
                if message is None:
                    message = var.payloadFiringNowLabel
                
                if id == var.startShowBtn:
                    var.showStarted.set()
                    server.updateShowStatus()
                    
                payload.deliverPayload(gpio, pin, id, message)
    else:
        print('system not armed!, not firing')
        flashArmedLED(2, 0.15)

def flashArmedLED(count, delay=1.0):
    for i in range(0, count):
        gpio.output(armedLED, True)
        time.sleep(delay)
        gpio.output(armedLED, False)
        time.sleep(delay)

def stopShow():
    var.showStarted.clear()
    
    for i in range(0, len(var.configuration['payloads'])):
        server.updatePayloadStatusLabel(i + 1, var.btnDisarmMidShowLabel)

def resetShow():
    for i in range(0, len(var.configuration['payloads'])):
        server.updatePayloadStatusLabel(i + 1, var.payloadFiringWaitingLabel)

def onArmed(channel):
    #read the armed status
    armedStatus = not gpio.input(armedSwitch)
    #print the current status to the console
    print(f'armed @ {channel}: {armedStatus}')
    #update the button LED
    gpio.output(armedLED, armedStatus)
    var.status['armed']['state'] = armedStatus
    #update all of the webserver buttons
    
    if armedStatus:
        resetShow()
    else:
        if var.showStarted.is_set():
            stopShow()

    server.emit('update_status', var.status)

def onShowStartButton(channel):
    pushState = not gpio.input(channel)
    if pushState:
        print(f"big red @ {channel} RISING edge")
        buttonPressed(1, 'Fired via Big Red!')
    else:
        print(f"big red @ {channel} FALLING edge")

def initHardware():
    if initializeBoard():
        print('board init complete!')
        if initializePins(): 
            print('pins init complete!')
            if registerEventHandlers():
                print("event registration complete!")

def initializeBoard():
    success = var.status['board']['state']
    print(f'current board init {success}')
    if not success:
        try:
            gpio.setmode(gpio.BCM)
            success = True
        except Exception as msg:
            print(f'Failed To Set Board Mode: {msg}')
    else:
        print('board already init')

    var.status['board']['state'] = success
    print(f'init board result {success}')
    return success

def initializePins():
    success = var.status['gpio']['state']

    print(f'current pins init {success}')

    try:
        for pin in payload.pins:
            print(f'setting payload pin {pin} as OUT')
            gpio.setup(pin, gpio.OUT)

        print(f'setting armedLED as OUT')
        gpio.setup(armedLED, gpio.OUT)
        print(f'setting showStartButton as IN')
        gpio.setup(showStartButton, gpio.IN, pull_up_down=gpio.PUD_UP)
        print(f'setting armedSwitch as IN')
        gpio.setup(armedSwitch, gpio.IN, pull_up_down=gpio.PUD_UP)
        success = True
    except Exception as msg:
        print(f'Failed To Init Pins: {msg}')

    var.status['gpio']['state'] = success
    print(f'init pins result {success}')
    return success

def registerEventHandlers():
    success = var.status['events']['state']
    print(f'current event handler reg {success}')
    if success:
        gpio.remove_event_detect(showStartButton)
        gpio.remove_event_detect(armedSwitch)
        
    try:
        gpio.add_event_detect(showStartButton, gpio.BOTH, callback=onShowStartButton, bouncetime=10)
        gpio.add_event_detect(armedSwitch, gpio.BOTH, callback=onArmed, bouncetime=10)
        success = True
    except Exception as msg:
        print(f'Failed To Register EventHandlers: {msg}')
    
    print(f'event handler reg result {success}')
    var.status['events']['state'] = success
    return success

def updateStatus():
    onArmed(armedSwitch)
    server.emit ('update_status', var.status)