// Every call to the backend is here

async function getJson(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) throw new Error(`${url} answered ${response.status}`);
  return response.json();
}

export function getReadings() {
  return getJson("/readings");
}

export function getAlerts() {
  return getJson("/alerts");
}

export function predict({ temperature, vibration, pressure }) {
  return getJson("/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ temperature, vibration, pressure }),
  });
}
