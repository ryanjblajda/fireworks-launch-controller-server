const socket = io();

let buttons = {};

socket.on('connect', onConnected);

socket.on('update_buttons', onUpdateButtons);

socket.on('update_status', onUpdateStatus);

socket.on('update_button', onUpdateButtonLabel);

socket.on('update_show_status', onUpdateShowStatus);

socket.on('update_show_mode', onUpdateShowMode);

function onConnected()
{
    socket.emit('request_buttons');
    socket.emit('request_status');
    socket.emit('request_show_status');
    socket.emit('request_show_mode');
}

function onUpdateShowMode(payload)
{
    console.log('update show mode')
    console.log(payload);
    relayEnableBtn = document.getElementById('use-relays-btn');

    if (payload.show_mode == true) {
        relayEnableBtn.classList = ""
        relayEnableBtn.innerText = "Use Relay Outputs";
    }
    else { 
        relayEnableBtn.classList = "pwm";
        relayEnableBtn.innerText = "Use PWM Outputs";
    }
}

function useRelaysClicked()
{
    console.log('toggle show mode')
    socket.emit('toggle_show_mode');
}

function onUpdateShowStatus(payload)
{
    console.log('update show status')
    console.log(payload);
    relayEnableBtn = document.getElementById('use-relays-btn');
    relayEnableBtn.disabled = payload.show_status;
}

function onUpdateButtonLabel(payload)
{
    Object.entries(payload).forEach((button) => {
        const labelElement = buttons[button[0]];
        if (labelElement) { labelElement.innerText = button[1].label; }
    });
}

function onButtonPressed(buttonID)
{
    console.log(buttonID)
    socket.emit('button_pressed', {'id': buttonID})
}

function generateStateString(state, armed)
{
    stateString = 'false';

    if (armed == true) {
        if (state == true) { stateString = '! armed !'; }
        else { stateString = 'not armed'; }
    }
    else {
        if (state == true) { stateString = "okay"; }
        else { stateString = "! error !"; }
    }

    return stateString.toUpperCase();
}

function onUpdateStatus(payload)
{
    const container = document.getElementById('armed-container');
    container.innerHTML = '';

    console.log(payload);

    Object.entries(payload).forEach((item, key) => {
        const wrapper = document.createElement('div');
        wrapper.style.textAlign = 'center';
        wrapper.classList = 'wrapper'

        const label = document.createElement('div');
        label.id = `label-${item[0]}`;
        label.innerText = item[1].content;
        label.classList = 'label'

        const status = document.createElement('div');
        status.id = `status-${item[0]}`;
        status.style.fontWeight = 'bold';

        status.classList = 'status'

        if (item[0] == 'armed') {
            if (item[1].state == true) { 
                status.style.color = 'red'; 
            }
            else { 
                status.style.color = 'green'; 
            }
        }
        else { 
            if (item[1].state == true) { 
                status.style.color = 'green'; 
            }
            else { 
                status.style.color = 'darkred'; 
            }
        }

        status.innerText = generateStateString(item[1].state, item[0] == 'armed')

        wrapper.appendChild(label);
        wrapper.appendChild(status);
        container.appendChild(wrapper);
    });
}

function onUpdateButtons(payload)
{
    const container = document.getElementById('buttons-container');
    console.log(payload);
    container.innerHTML = '';
    buttons = {};

    Object.entries(payload).forEach((button, key) => {
        const wrapper = document.createElement('div');
        wrapper.classList = 'wrapper'

        const label = document.createElement('div');
        label.id = `label-${button[0]}`;
        label.innerText = button[1].label;
        label.classList = 'label'

        const btn = document.createElement('button');
        btn.innerText = button[1].content;
        btn.classList = 'fire';
        btn.disabled = button[1].disabled;
        btn.onclick = () => { onButtonPressed(button[0]) };

        wrapper.appendChild(label);
        wrapper.appendChild(btn);
        container.appendChild(wrapper);

        buttons[button[0]] = label;
    });
}