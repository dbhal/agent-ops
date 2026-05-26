import api from './api';

export async function createResearch(query, maxIterations = 3) {
  const { data } = await api.post('/research', { query, max_iterations: maxIterations });
  return data;
}

export async function listRuns(limit = 20, offset = 0) {
  const { data } = await api.get('/research', { params: { limit, offset } });
  return data;
}

export async function getRun(runId) {
  const { data } = await api.get(`/research/${runId}`);
  return data;
}

export async function deleteRun(runId) {
  const { data } = await api.delete(`/research/${runId}`);
  return data;
}

export async function getRunTraces(runId) {
  const { data } = await api.get(`/research/${runId}/traces`);
  return data;
}

export async function getAgentConfigs() {
  const { data } = await api.get('/config/agents');
  return data;
}

export async function updateAgentConfig(agentName, config) {
  const { data } = await api.put(`/config/agents/${agentName}`, config);
  return data;
}

export async function getMetrics() {
  const { data } = await api.get('/metrics/summary');
  return data;
}

export function streamRun(runId, onEvent) {
  const evtSource = new EventSource(`/api/v1/research/${runId}/stream`);

  const events = ['run_started', 'status_update', 'agent_complete', 'critic_decision', 'run_complete', 'run_failed', 'timeout'];
  events.forEach(eventType => {
    evtSource.addEventListener(eventType, (e) => {
      const data = JSON.parse(e.data);
      onEvent(eventType, data);
      if (['run_complete', 'run_failed', 'timeout'].includes(eventType)) {
        evtSource.close();
      }
    });
  });

  evtSource.onerror = () => {
    evtSource.close();
  };

  return evtSource;
}
