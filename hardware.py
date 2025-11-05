import payload
import time
import server
import var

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
            id = int(id)

        pin = getPinFromID(id)

        if id == var.btn1Name:
            var.showStarted.set()
            server.updateShowStatus()

        if pin:
            with var.objectLock:
                var.showStatus[var.currentPayloadKey] = id
                var.showStatus[var.currentCountdownKey] = var.discreteTriggerBtns[id]['countdown_time']   

            if message is not None:
                payload.deliverPayload(gpio, var.discreteTriggerBtns[id]['pin'], id, message)
            else:
                payload.deliverPayload(gpio, var.discreteTriggerBtns[id]['pin'], id)

            if var.discreteTriggerBtns.get(id - 1) and discrete:
                server.updateButtonLabel(id - 1, f"Payload {id - 1} Should Be Complete")


    else:
        print('system not armed!, not firing')
        flashArmedLED(2, 0.15)

def getPinFromID(id):
    pin = None
    if var.discreteTriggerBtns.get(id) is not None:
        pin = var.discreteTriggerBtns.get(id)['pin']
    return pin    

def flashArmedLED(count, delay=1):
    for i in range(0, count):
        gpio.output(armedLED, True)
        time.sleep(delay)
        gpio.output(armedLED, False)
        time.sleep(delay)

def stopShow():
    var.showStarted.clear()
    server.updateButtonLabel(var.btn1Name, var.btnDisarmMidShowLabel)
    server.updateButtonLabel(var.btn2Name, var.btnDisarmMidShowLabel)
    server.updateButtonLabel(var.btn3Name, var.btnDisarmMidShowLabel)
    server.updateButtonLabel(var.btn4Name, var.btnDisarmMidShowLabel)

def resetShow():
    server.updateButtonLabel(var.btn1Name, var.btn1Label)
    server.updateButtonLabel(var.btn2Name, var.btn2Label)
    server.updateButtonLabel(var.btn3Name, var.btn3Label)
    server.updateButtonLabel(var.btn4Name, var.btn4Label)

def onArmed(channel):
    #read the armed status
    armedStatus = not gpio.input(armedSwitch)
    #print the current status to the console
    print(f'armed @ {channel}: {armedStatus}')
    #update the button LED
    gpio.output(armedLED, armedStatus)
    var.status['armed']['state'] = armedStatus
    #update all of the webserver buttons
    for key, value in var.discreteTriggerBtns.items():
        value['disabled'] = not armedStatus
    
    if armedStatus:
        resetShow()
    else:
        if var.showStarted.is_set():
            stopShow()

    server.emit('update_buttons', var.discreteTriggerBtns)
    server.emit('update_status', var.status)

def onShowStartButton(channel):
    pushState = not gpio.input(channel)
    if pushState:
        print(f"big red @ {channel} RISING edge")
        buttonPressed(var.btn1Name, 'Fired via Big Red!')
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
        payload1Pin = var.discreteTriggerBtns[var.btn1Name]['pin']
        print(f'setting payload1Pin {payload1Pin} as OUT')
        gpio.setup(payload1Pin, gpio.OUT)
        payload2Pin = var.discreteTriggerBtns[var.btn2Name]['pin']
        print(f'setting payload2Pin {payload2Pin} as OUT')
        gpio.setup(payload2Pin, gpio.OUT)
        payload3Pin = var.discreteTriggerBtns[var.btn3Name]['pin']
        print(f'setting payload3Pin {payload3Pin} as OUT')
        gpio.setup(payload3Pin, gpio.OUT)
        payload4Pin = var.discreteTriggerBtns[var.btn4Name]['pin']
        print(f'setting payload4Pin {payload4Pin} as OUT')
        gpio.setup(payload4Pin, gpio.OUT)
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