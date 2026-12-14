import {fetchReply} from './api.js';
import {readHistory, readSetting, saveHistory, saveSetting} from './storage.js';

const messages = document.querySelector('#messages');
const form = document.querySelector('#chat-form');
const input = document.querySelector('#message');
const send = document.querySelector('#send');
const typing = document.querySelector('#typing');
const quickButtons = document.querySelectorAll('[data-message]');
const themeButton = document.querySelector('#theme');
const clearButton = document.querySelector('#clear');
let busy = false;
let revision = 0;
const history = readHistory();

function renderMessage({text, sender, timestamp}) {
  const row = document.createElement('div');
  row.className = `message ${sender}`;
  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.textContent = text;
  const time = document.createElement('time');
  time.dateTime = timestamp;
  time.textContent = new Date(timestamp).toLocaleTimeString('ru-RU', {hour: '2-digit', minute: '2-digit'});
  row.append(bubble, time);
  messages.append(row);
  messages.scrollTop = messages.scrollHeight;
}

function addMessage(text, sender) {
  const entry = {text, sender, timestamp: new Date().toISOString()};
  renderMessage(entry);
  history.push(entry);
  saveHistory(history);
}

function welcome() {
  renderMessage({
    text: 'Привет! Я Botty — бот поддержки. Напишите «помощь» или выберите тему ниже.',
    sender: 'bot',
    timestamp: new Date().toISOString()
  });
}

function setBusy(value) {
  busy = value;
  typing.hidden = !value;
  send.disabled = value;
  quickButtons.forEach(button => button.disabled = value);
}

async function sendMessage(text) {
  const message = text.trim();
  if (!message || busy || message.length > 1000) return;
  const current = revision;
  addMessage(message, 'user');
  input.value = '';
  input.setCustomValidity('');
  setBusy(true);
  try {
    const [reply] = await Promise.all([
      fetchReply(message),
      new Promise(resolve => setTimeout(resolve, 600))
    ]);
    if (current === revision) addMessage(reply, 'bot');
  } catch {
    if (current === revision) addMessage('Не удалось получить ответ. Проверьте, запущен ли сервер, и попробуйте ещё раз.', 'bot');
  } finally {
    if (current === revision) setBusy(false);
  }
}

form.addEventListener('submit', event => {
  event.preventDefault();
  if (!input.value.trim()) {
    input.setCustomValidity('Введите сообщение.');
    input.reportValidity();
    return;
  }
  sendMessage(input.value);
});
input.addEventListener('input', () => input.setCustomValidity(''));
quickButtons.forEach(button => button.addEventListener('click', () => sendMessage(button.dataset.message)));
clearButton.addEventListener('click', () => {
  revision++;
  history.length = 0;
  saveHistory(history);
  messages.replaceChildren();
  input.value = '';
  input.setCustomValidity('');
  setBusy(false);
  welcome();
});

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  themeButton.textContent = theme === 'dark' ? '☀' : '☾';
  saveSetting('botty-theme', theme);
}
const initialTheme = readSetting('botty-theme') === 'dark' ? 'dark' : 'light';
setTheme(initialTheme);
themeButton.addEventListener('click', () => setTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark'));
document.querySelector('#startup-message').remove();
input.disabled = false;
themeButton.disabled = false;
clearButton.disabled = false;
setBusy(false);
welcome();
history.forEach(renderMessage);
