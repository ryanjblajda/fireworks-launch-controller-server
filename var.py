from threading import Event, Lock

btn1Name = 1
btn2Name = 2
btn3Name = 3
btn4Name = 4

btn1Label = 'Payload 1: (Bold Colors) Starts Show'
btn2Label = 'Payload 2: (Military Demolition) Waiting for Payload 1 Complete'
btn3Label = 'Payload 3: (New Yorker Salute Finale) Waiting for Payload 2 Complete'
btn4Label = 'Payload 4: (Painted Galaxy) Waiting for Payload 3 Complete'

btnDisarmMidShowLabel = "DISARMED MID-SHOW"

discreteTriggerBtns = {
    btn1Name:         {'label':btn1Label,   'content':'Begin Show!',    'disabled':True, 'pin':None, 'pwm':50, 'pulse':.7, 'countdown_time':40},
    btn2Name:         {'label':btn2Label,   'content':'Fire Now!',      'disabled':True, 'pin':None, 'pwm':50, 'pulse':.7, 'countdown_time':75},
    btn3Name:         {'label':btn3Label,   'content':'Fire Now!',      'disabled':True, 'pin':None, 'pwm':50, 'pulse':.7, 'countdown_time':55},
    btn4Name:         {'label':btn4Label,   'content':'Fire Now!',      'disabled':True, 'pin':None, 'pwm':50, 'pulse':.7, 'countdown_time':25},
}

status = {
    'armed':    {'content':'System Armed', 'state': False},
    'board':    {'content':'Board Configured', 'state':False},
    'gpio':     {'content':'Inputs/Outputs Configured', 'state':False},
    'events':   {'content':'Events Registered', 'state':False},
}

showStarted = Event()

objectLock = Lock()

currentPayloadKey = 'current_payload'
currentCountdownKey = 'current_countdown'

showStatus = { currentPayloadKey: '', currentCountdownKey:0 }

payloadFrequency = 125
#payloadFrequency = 9000 only for LED testing
relayPayloadMode = True