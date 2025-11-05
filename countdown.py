import var
import time
import hardware
import server

def countdownLoop():
    print('countdown monitor thread started')
    print('waiting for show start...')
    var.showStarted.wait()
    print('show started event!')
    while True:
        #only continue if show is still started
        if not var.showStarted.is_set():
            print("show stopped!")
            server.updateShowStatus()
        
        var.showStarted.wait()

        try:
            with var.objectLock:
                currentCountdownValue = var.showStatus[var.currentCountdownKey]

            tempCountdownValue = currentCountdownValue - 1
            if tempCountdownValue < 0:
                server.updateButtonLabel(var.showStatus[var.currentPayloadKey], f'Payload {var.showStatus[var.currentPayloadKey]} Complete!')
                
                with var.objectLock:
                    tempNextPayload = var.showStatus[var.currentPayloadKey] + 1

                if tempNextPayload <= var.btn4Name:
                    hardware.buttonPressed(tempNextPayload, f'Payload {tempNextPayload} Auto-Delivery Firing')
                else:
                    #reset the show, its complete
                    var.showStatus[var.currentPayloadKey] = 1
                    var.showStarted.clear()
            else:
                with var.objectLock:
                    var.showStatus[var.currentCountdownKey] = tempCountdownValue
                server.updateButtonLabel(var.showStatus[var.currentPayloadKey], f'Payload {var.showStatus[var.currentPayloadKey]} Time Remaining: {tempCountdownValue}s')
        
        except KeyError as msg:
            print(f'error getting key: {msg}')
        
        time.sleep(1)