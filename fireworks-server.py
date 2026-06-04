import server
import var
import hardware
import payload
import countdown
import config
from threading import Thread, Event, Lock

#sudo -E env PATH=$PATH python fireworks-server.py

countDownThread = Thread(target=countdown.countdownLoop, daemon=True)

if __name__ == '__main__':
    try:
        var.configuration = config.loadConfig()
        
        if var.configuration is None:
            print('error loading configuration, exiting')
            exit()

        payload.configurePayloadMode()
        hardware.initHardware()
                    
        countDownThread.start()
        server.websocket.run(server.app, port=80, host='0.0.0.0', allow_unsafe_werkzeug=True)
    except Exception as msg:
        print(msg)
    finally:
        try:
            hardware.cleanup() 
        except Exception as msg:
            print(f'Error cleaning up {msg}')