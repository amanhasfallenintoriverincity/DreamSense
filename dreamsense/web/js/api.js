async function request(method, url, body, signal) {
  let response;
  try {
    response = await fetch(url, {
      method,
      signal,
      headers: body ? { 'Content-Type': 'application/json' } : {},
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch (error) {
    if (error.name === 'AbortError') throw error;
    throw new Error('DreamSense 서버에 연결할 수 없어요. python run.py 가 켜져 있는지 확인해 주세요.');
  }
  if (response.status === 204) return null;
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const error = new Error(typeof data?.detail === 'string' ? data.detail : '입력한 내용을 다시 확인해 주세요.');
    error.status = response.status;
    throw error;
  }
  return data;
}

const id = (value) => encodeURIComponent(value);

export const api = {
  status: () => request('GET', '/api/v1/status'),
  analyze: (content, signal) => request('POST', '/api/v1/dreams/analyze', { content }, signal),
  list: (query = {}) => request('GET', `/api/v1/dreams?${new URLSearchParams(Object.entries(query).filter(([, v]) => v))}`),
  get: (dream) => request('GET', `/api/v1/dreams/${id(dream)}`),
  create: (body) => request('POST', '/api/v1/dreams', body),
  update: (dream, body) => request('PUT', `/api/v1/dreams/${id(dream)}`, body),
  remove: (dream) => request('DELETE', `/api/v1/dreams/${id(dream)}`),
  feel: (dream, feeling) => request('PUT', `/api/v1/dreams/${id(dream)}/feeling`, { feeling }),
  removeAll: (confirm) => request('DELETE', '/api/v1/dreams', { confirm }),
  insights: (period) => request('GET', `/api/v1/insights?period=${Number(period)}`),
  constellation: () => request('GET', '/api/v1/constellation'),
  addDemo: () => request('POST', '/api/v1/demo'),
  clearDemo: () => request('DELETE', '/api/v1/demo'),
  importBackup: (backup) => request('POST', '/api/v1/import', backup),
};
