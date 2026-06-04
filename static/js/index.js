const socket = io();

let buttons = {};

let configuration = {};

let systemArmed = false;
let showRunning = false;

socket.on('connect', onConnected);

socket.on('update_buttons', onUpdateButtons);

socket.on('update_status', onUpdateStatus);

socket.on('update_payload_status_label', onUpdatePayloadStatusLabel);

socket.on('update_show_status', onUpdateShowStatus);

socket.on('update_show_mode', onUpdateShowMode);

socket.on('update_configuration', onUpdateConfiguration);

function onConnected()
{
    console.log('websocket connected');

    socket.emit('request_buttons');
    socket.emit('request_status');
    socket.emit('request_show_status');
    socket.emit('request_show_mode');
    socket.emit('request_configuration');
}

function onUpdateShowMode(payload)
{
    console.log(payload);
    const relayEnableBtn = document.getElementById('use-relays-btn');

    if (relayEnableBtn == null) { return; }
    console.log('update show mode')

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

function updateRelayButtons(status)
{
    const relayEnableBtn = document.getElementById('use-relays-btn');
    if (relayEnableBtn) { relayEnableBtn.disabled = status; }
}

function updateConfigurationControls(disabled)
{
    console.log('update configuration controls');
    console.log(disabled);
    const configControls = document.getElementById('config-container');
    if (configControls) { 
        if (disabled == true) { configControls.classList.add('disabled'); }
        else { configControls.classList.remove('disabled'); }
    }
}

function updateStartShowButtonLabel(status)
{
    const buttonContainer = document.getElementById('start-show-container');
    
    if (buttonContainer) {
        buttonContainer.querySelectorAll('button').forEach((btn) => {
            btn.innerText = status ? 'Show Running...' : 'Start Show!';
        });
    }
}

function updateStartShowButtonEnableStatus(enable)
{
    const startShowContainer = document.getElementById('start-show-container');
    if (startShowContainer) {
        startShowContainer.querySelectorAll('button').forEach((btn) => {
            btn.disabled = !enable;
        });
    }
}

function onUpdateShowStatus(payload)
{
    console.log('update show status')
    console.log(payload);

    showRunning = payload.show_status;

    updateRelayButtons(payload.show_status);
    updateStartShowButtonLabel(payload.show_status);
    updateStartShowButtonEnableStatus(!showRunning && systemArmed);

    updateConfigurationControls(showRunning || systemArmed);
}

function onUpdatePayloadStatusLabel(payload)
{
    console.log(payload);
    console.log('update button label');
    const status = document.getElementById(`payload-${payload.id}-status`);
    if (status) { status.innerText = payload.status; }
}

function onButtonPressed(id)
{
    console.log('payload fire request: ' + id);
    socket.emit('button_pressed', {'id': id});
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

function onSystemArmed(armed)
{
    systemArmed = armed;

    const buttonContainer = document.getElementById('buttons-container');
    
    if (buttonContainer) {
        buttonContainer.querySelectorAll('button').forEach((btn) => {
            btn.disabled = !armed;
        });
    }

    updateStartShowButtonEnableStatus(!showRunning && systemArmed);
}

function updateSystemStatus(payload)
{
    const container = document.getElementById('armed-container');
    console.log(payload);
    onSystemArmed(payload.armed.state);

    if (container) {
        console.log('update system status');
        container.innerHTML = '';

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
                armed = item[1].state;

                if (item[1].state == true) { status.style.color = 'red'; }
                else { status.style.color = 'green'; }
            }
            else { 
                if (item[1].state == true) { status.style.color = 'green'; }
                else { status.style.color = 'darkred'; }
            }

            status.innerText = generateStateString(item[1].state, item[0] == 'armed')

            wrapper.appendChild(label);
            wrapper.appendChild(status);
            container.appendChild(wrapper);
        });
    }
}

function onUpdateStatus(payload)
{
    console.log('update status');
    updateSystemStatus(payload);
    updateConfigurationControls(showRunning || systemArmed);
}

function onUpdateButtons(payload)
{
    const container = document.getElementById('buttons-container');
    
    if (container == null) { return; }
    console.log('update buttons');

    console.log(payload);
    
    container.innerHTML = '';
    
    buttons = {};

    Object.entries(payload).forEach((item, key) => {
        console.log(item);
        console.log(key);

        const wrapper = document.createElement('div');
        wrapper.classList = 'wrapper'

        const name = document.createElement('div');
        name.id = `payload-${key+1}-name`;
        name.innerText = item[1].name;
        name.classList = 'payload-label'

        const status = document.createElement('div');
        status.id = `payload-${key+1}-status`;
        status.innerText = item[1].status;
        status.classList = 'payload-status'

        const btn = document.createElement('button');
        btn.innerText = item[1].btn_content;
        btn.classList = 'fire';

        btn.onclick = () => { onButtonPressed(key + 1) };

        wrapper.appendChild(name);
        wrapper.appendChild(status);
        wrapper.appendChild(btn);

        container.appendChild(wrapper);
    });
}

function updateErrorContainer(error, errorHeading, errorText)
{
    const errorContainer = document.getElementById('error-container');
    
    if (errorContainer == null) { return false; }
    console.log('update error container');

    if (error == true) {
        
        const errorMessageContainer = document.getElementById('error-text');
        const errorHeadingContainer = document.getElementById('error-heading');

        if (errorContainer && errorMessageContainer && errorHeadingContainer) {
            errorHeadingContainer.innerText = errorHeading;
            errorMessageContainer.innerText = errorText;
        }
    }
    else { errorContainer.classList.add('hidden'); }

    return true;
}

function generatePayloadConfigurationControls(payload)
{
    const payloadDetailsContainer = document.getElementById('payload-details-container');

    if (payloadDetailsContainer) {
        payloadDetailsContainer.querySelectorAll(':not(template)').forEach(child => child.remove());
        const template = payloadDetailsContainer.querySelector('template');

        if (template) {
            Object.entries(payload).forEach(([key, data], index) => {
                //console.log(data); 
                //console.log(key); 

                const clone = template.content.cloneNode(true);
                const inputs = clone.querySelectorAll('input');
                const labels = clone.querySelectorAll('.label');

                if (labels) { 
                    labels[0].innerText = `Payload ${index + 1}`; 
                }

                inputs[0].placeholder = `Payload ${index + 1} Name`;
                inputs[0].id = `payload-${index + 1}-name-input`;
                inputs[0].value = data.name || ''; 
                inputs[1].placeholder = `(s)`;
                inputs[1].id = `payload-${index + 1}-fire-time-input`;
                inputs[1].value = data.fire_time || '';

                labels[1].htmlFor = inputs[0].id;
                labels[2].htmlFor = inputs[1].id;

                payloadDetailsContainer.appendChild(clone);
            });
        }
    }
}

function onUpdateConfiguration(payload)
{
    const result = updateErrorContainer(payload.error, payload.error_heading, payload.error_message);

    if (payload.error == false) {
        console.log('update configuration');

        configuration = payload.payloads

        const payloadCountInput = document.getElementById('payload-count-input');
        const payloadCountContainer = document.getElementById('payload-count-container');

        if (payloadCountInput) {
            payloadCountInput.value = payload.payload_count;
        }

        generatePayloadConfigurationControls(configuration);
    }
}

function onPayloadCountChanged(count)
{
    if (configuration.length < count) 
    {
        for (let i = configuration.length; i < count; i++) {
            configuration.push({
                name: '',
                fire_time: ''
            });
        }
    }
    else if (configuration.length > count)
    {
        configuration.length = count;
    }

    generatePayloadConfigurationControls(configuration);
}

function generateConfiguration()
{
    const payloadDetailsContainer = document.getElementById('payload-details-container');

    if (payloadDetailsContainer) {
        const payloads = {payloads: []};
        for (let i = 0; i < configuration.length; i++) {
            const nameInput = document.getElementById(`payload-${i + 1}-name-input`);
            const fireTimeInput = document.getElementById(`payload-${i + 1}-fire-time-input`);

            payloads.payloads.push({
                name: nameInput ? nameInput.value : '',
                fire_time: fireTimeInput ? fireTimeInput.value : ''
            });
        }
        return payloads;
    }
}

function writeConfiguration()
{
    console.log('write configuration');
    socket.emit('write_configuration', generateConfiguration());
}

document.addEventListener('DOMContentLoaded', () => {
    const payloadCountInput = document.getElementById('payload-count-input');

    if (payloadCountInput) {
        payloadCountInput.addEventListener('input', (e) => {
            const countValue = parseInt(e.target.value, 10);
            
            console.log('payload count changed to:', countValue);

            onPayloadCountChanged(countValue);
        });
    }
});