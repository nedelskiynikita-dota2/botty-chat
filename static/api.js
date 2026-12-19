async function request(path, method = 'GET', data) {
  const options = { method, signal: AbortSignal.timeout(15000) };
  if (data) {
    options.headers = { 'Content-Type': 'application/json' };
    options.body = JSON.stringify(data);
  }

  let response;
  try {
    response = await fetch(path, options);
  } catch {
    throw new Error('Нет связи с сервером. Проверьте подключение и повторите попытку.');
  }

  if (response.status === 204) return;
  const result = await response.json();
  if (!response.ok) {
    const error = new Error(result.detail || 'Ошибка сервера');
    error.status = response.status;
    throw error;
  }
  return result;
}

export const api = {
  register: data => request('/auth/register', 'POST', data),
  login: data => request('/auth/login', 'POST', data),
  logout: () => request('/auth/logout', 'POST'),
  account: () => request('/auth/me'),
  createSession: () => request('/chat/session', 'POST'),
  history: id => request('/chat/history/' + id),
  clear: id => request('/chat/history/' + id, 'DELETE'),
  send: (id, message) => request('/chat/message', 'POST', { session_id: id, message }),
};
