// Every call to the backend is here

async function getJson(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${url} answered ${response.status}`);
  return response.json();
}

export function getMachines() {
  return getJson("/machines");
}

export function getReadings(machine) {
  return getJson(`/readings?machine=${encodeURIComponent(machine)}`);
}

export function getAlerts() {
  return getJson("/alerts");
}
