import config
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
            #print(f"{type(currentCountdownValue)} ? {currentCountdownValue}")
            tempCountdownValue = int(currentCountdownValue) - 1

            if tempCountdownValue < 0:
                server.updatePayloadStatusLabel(var.showStatus[var.currentPayloadKey], var.payloadFiringCompleteLabel)
                
                with var.objectLock:
                    tempNextPayload = var.showStatus[var.currentPayloadKey] + 1

                if tempNextPayload <= len(var.configuration['payloads']):
                    hardware.buttonPressed(tempNextPayload, f'Auto-Delivery Firing')
                else:
                    #reset the show, its complete
                    var.showStatus[var.currentPayloadKey] = -1
                    var.showStarted.clear()
                    server.updateShowStatus()
                    hardware.resetShow()
            else:
                with var.objectLock:
                    var.showStatus[var.currentCountdownKey] = tempCountdownValue
                server.updatePayloadStatusLabel(var.showStatus[var.currentPayloadKey], f'Time Remaining: {tempCountdownValue}s')
        
        except KeyError as msg:
            print(f'error getting key: {msg}')
        
        time.sleep(1)