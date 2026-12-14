export function readSetting(key) {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}

export function saveSetting(key, value) {
  try {
    localStorage.setItem(key, value);
  } catch {
    // The chat also works when storage is disabled or full.
  }
}

const historyKey = 'botty-history';

export function readHistory() {
  try {
    const history = JSON.parse(readSetting(historyKey));
    if (!Array.isArray(history)) return [];

    return history.filter(entry =>
      entry &&
      typeof entry.text === 'string' &&
      (entry.sender === 'bot' || entry.sender === 'user') &&
      typeof entry.timestamp === 'string' &&
      Number.isFinite(Date.parse(entry.timestamp))
    );
  } catch {
    return [];
  }
}

export function saveHistory(history) {
  saveSetting(historyKey, JSON.stringify(history));
}
