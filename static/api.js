export async function fetchReply(message) {
  const response = await fetch('/api/chat', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({message})
  });
  if (!response.ok) throw new Error('Ошибка сервера');

  const {reply} = await response.json();
  if (typeof reply !== 'string') throw new Error('Некорректный ответ сервера');
  return reply;
}
