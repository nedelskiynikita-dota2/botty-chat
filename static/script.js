import { api } from './api.js';
import { readSetting, saveSetting } from './storage.js';

const byId = id => document.getElementById(id);
const messages = byId('messages');
const input = byId('message');
const quickButtons = document.querySelectorAll('[data-message]');
let sessionId;
let registering = false;
let busy = false;

function showError(message = '') {
  byId('error').textContent = message;
  byId('error').hidden = !message;
}

function setMode(register) {
  registering = register;
  byId('login').setAttribute('aria-pressed', String(!register));
  byId('register').setAttribute('aria-pressed', String(register));
  byId('login-hint').hidden = !register;
  byId('password').autocomplete = register ? 'new-password' : 'current-password';
  byId('password').placeholder = register ? 'Не менее 8 символов' : 'Введите пароль';
  byId('submit-auth').textContent = register ? 'Создать аккаунт' : 'Войти в чат';
  showError();
}

function showLogin() {
  sessionId = null;
  messages.replaceChildren();
  input.value = '';
  byId('auth-form').reset();
  byId('panel').classList.remove('in-chat');
  byId('chat').hidden = byId('logout').hidden = true;
  byId('subtitle').textContent = 'Чат-бот поддержки';
  byId('auth').hidden = false;
  setMode(false);
}

function addMessage(text, sender, date = new Date()) {
  const row = document.createElement('div');
  row.className = 'message ' + sender;
  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.textContent = text;
  const time = document.createElement('time');
  time.dateTime = date.toISOString();
  time.textContent = date.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' });
  row.append(bubble, time);
  messages.append(row);
  messages.scrollTop = messages.scrollHeight;
  return row;
}

async function openChat(account) {
  sessionId = account.session_id ?? (await api.createSession()).session_id;
  const history = await api.history(sessionId);
  byId('auth').hidden = true;
  byId('auth-form').reset();
  byId('panel').classList.add('in-chat');
  byId('subtitle').textContent = account.username;
  byId('chat').hidden = byId('logout').hidden = false;
  messages.replaceChildren();
  if (!history.length) {
    addMessage('Привет! Я Botty. Помогу с оплатой, заказом или возвратом. О чём хотите спросить?', 'bot');
  }
  for (const item of history) addMessage(item.text, item.sender, new Date(item.sent_at));
}

function setBusy(value, typing = false) {
  busy = value;
  byId('typing').hidden = !typing;
  for (const button of document.querySelectorAll('button:not(#theme)')) {
    button.disabled = value;
  }
  byId('username').readOnly = byId('password').readOnly = value;
}

async function perform(action, typing = false) {
  if (busy) return;
  setBusy(true, typing);
  showError();
  try {
    await action();
  } catch (error) {
    if (error.status === 401 && sessionId) showLogin();
    showError(error.message);
  } finally {
    setBusy(false);
  }
}

byId('login').onclick = () => setMode(false);
byId('register').onclick = () => setMode(true);
byId('auth-form').addEventListener('submit', event => {
  event.preventDefault();
  const username = byId('username').value.trim();
  const password = byId('password').value;
  if (!/^[a-zа-яё0-9_-]{3,32}$/iu.test(username)) {
    return showError('Проверьте логин. ' + byId('login-hint').textContent + '.');
  }
  if (!password.trim()) return showError('Пароль не может состоять из пробелов.');
  perform(async () => {
    if (registering) {
      await api.register({ username, password });
      setMode(false);
    }
    await openChat(await api.login({ username, password }));
  });
});

byId('logout').onclick = () => perform(async () => {
  await api.logout();
  showLogin();
});

function sendMessage(text) {
  if (busy) return;
  const message = text.trim();
  if (!message || message.length > 1000) return showError('Введите от 1 до 1000 символов.');
  perform(async () => {
    const row = addMessage(message, 'user');
    input.value = '';
    input.focus();
    try {
      const result = await api.send(sessionId, message);
      await new Promise(resolve => setTimeout(resolve, 600));
      addMessage(result.reply, 'bot');
    } catch (error) {
      row.remove();
      if (!input.value) input.value = message;
      throw error;
    }
  }, true);
}

byId('chat-form').addEventListener('submit', event => {
  event.preventDefault();
  sendMessage(input.value);
});
quickButtons.forEach(button => button.onclick = () => sendMessage(button.dataset.message));
byId('clear').onclick = () => perform(async () => {
  await api.clear(sessionId);
  messages.replaceChildren();
  input.value = '';
  input.focus();
});

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  byId('theme').textContent = theme === 'dark' ? '☀' : '☾';
  saveSetting('botty-theme', theme);
}

setTheme(readSetting('botty-theme') === 'dark' ? 'dark' : 'light');
byId('theme').onclick = () => setTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');

try {
  await openChat(await api.account());
} catch (error) {
  showLogin();
  if (error.status !== 401) showError(error.message);
}
