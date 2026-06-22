from threading import Event, Lock

fireNow = 'Fire Now!'

btnDisarmMidShowLabel = "DISARMED MID-SHOW"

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

showStatus = { currentPayloadKey: 0, currentCountdownKey: 0 }

payloadAttempts = 3
payloadInterval = 0.7

startShowBtn = 1

payloadFiringNowLabel = 'Firing Now!'
payloadFiringCompleteLabel = 'Firing Complete!'
payloadFiringWaitingLabel = 'Waiting To Fire...'
payloadFiringCompleteAssumptionLabel = "Firing Complete! (Assumption)"

configuration = {}