import var
import time
import server
import hardware

payload1Relay = 22
payload2Relay = 27
payload3Relay = 17
payload4Relay = 10

payload1FET = 12
payload2FET = 13
payload3FET = 18
payload4FET = 19

#configure whether the system uses relays to trigger the payloads or not
def configurePayloadMode():
    payload1Pin = None
    payload2Pin = None
    payload3Pin = None
    payload4Pin = None

    if var.relayPayloadMode:
        payload1Pin = payload1Relay
        payload2Pin = payload2Relay
        payload3Pin = payload3Relay
        payload4Pin = payload4Relay
    else:
        payload1Pin = payload1FET
        payload2Pin = payload2FET
        payload3Pin = payload3FET
        payload4Pin = payload4FET

    var.discreteTriggerBtns[var.btn1Name]['pin'] = payload1Pin
    var.discreteTriggerBtns[var.btn2Name]['pin'] = payload2Pin
    var.discreteTriggerBtns[var.btn3Name]['pin'] = payload3Pin
    var.discreteTriggerBtns[var.btn4Name]['pin'] = payload4Pin

    print(f"setting payload1Pin {var.discreteTriggerBtns[var.btn1Name]['pin']} as OUT")
    print(f"setting payload2Pin {var.discreteTriggerBtns[var.btn2Name]['pin']} as OUT")
    print(f"setting payload3Pin {var.discreteTriggerBtns[var.btn3Name]['pin']} as OUT")
    print(f"setting payload4Pin {var.discreteTriggerBtns[var.btn4Name]['pin']} as OUT")

    try:
        hardware.initHardware()
    except Exception as msg:
        print(f'error re-init pins {msg}')

    server.updateShowMode()

def deliverPayload(gpio, pin, id, message="Firing Now!"):
    server.updateButtonLabel(id, message)
    try:
        sleep = var.discreteTriggerBtns[id]['pulse']
        duty = var.discreteTriggerBtns[id]['pwm']
        if pin is not None:
            if var.relayPayloadMode:
                print(f'delivering payload via relay @ {pin} //  btn id: {id} for {sleep}s')
                gpio.output(pin, True)
                print(f'payload active via relay @ {pin} //  btn id: {id}')
                time.sleep(sleep)
                print(f'payload de-activated via relay @ {pin} //  btn id: {id}')
                gpio.output(pin, False)
                server.updateButtonLabel(id, 'Firing Complete!')
            else:
                print(f'delivering payload via PWM mosfet @ {pin} // btn id: {id}')
                pwm = gpio.PWM(pin, var.payloadFrequency)
                pwm.start(duty)
                print(f'payload active via pwm @ {pin} //  btn id: {id}: {var.payloadFrequency}Hz -> {duty}% duty cycle for {sleep}s')
                time.sleep(sleep)
                print(f'payload de-activated via pwm stop @ {pin} //  btn id: {id}')
                pwm.stop()
                server.updateButtonLabel(id, 'Firing Complete!')
        else:
            print('PIN NONE!!! STOPPING SHOW')
            var.showStarted.clear()
    except Exception as msg:
        print(f"error delivering payload {msg}")
