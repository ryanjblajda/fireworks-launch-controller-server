import var
import time
import server
import hardware

payload1Relay = 22
payload2Relay = 27
payload3Relay = 17
payload4Relay = 10
payload5Relay = 12
payload6Relay = 13
payload7Relay = 18
payload8Relay = 19

pins = [
    payload1Relay, payload2Relay, payload3Relay, payload4Relay, 
    payload5Relay, payload6Relay, payload7Relay, payload8Relay
]

#configure whether the system uses relays to trigger the payloads or not
def configurePayloadMode():
    try:
        hardware.initHardware()
    except Exception as msg:
        print(f'error re-init pins {msg}')

    server.updateShowMode()

def deliverPayload(gpio, pin, id, message):
    try:
        sleep = var.payloadInterval

        if pin is not None:
            for attempt in range(0, var.payloadAttempts):
                print(f'delivering payload (attempt: {attempt + 1}) via relay @ {pin} // payload: {id} for {sleep}s')
                server.updatePayloadStatusLabel(id, f'{message} (attempt: {attempt + 1})')
                gpio.output(pin, True)
                print(f'payload active via relay @ {pin} //  payload: {id}')
                time.sleep(sleep)
                print(f'payload de-activated via relay @ {pin} //  payload: {id}')
                gpio.output(pin, False)
                time.sleep(sleep)

            server.updatePayloadStatusLabel(id, 'Firing Complete!')
        else:
            print('PIN NONE!!! STOPPING SHOW')
            var.showStarted.clear()
    except Exception as msg:
        print(f"error delivering payload {msg}")
