import { useEffect, useState } from "react";
import AlertHistory from "./AlertHistory.jsx";
import { getAlerts, getReadings, predict } from "./api.js";
import SensorChart from "./SensorChart.jsx";
import Status from "./Status.jsx";

export default function App() {
  // State: when one of these changes, React redraws the page
  const [readings, setReadings] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [prediction, setPrediction] = useState(null);
  const [error, setError] = useState(false);

  // Ask the backend for new data every 2 seconds
  useEffect(() => {
    let timer;
    let closed = false;

    async function refresh() {
      try {
        const data = await getReadings();
        const history = await getAlerts();
        const result = data.length ? await predict(data.at(-1)) : null;
        if (closed) return;
        setReadings(data);
        setAlerts(history);
        setPrediction(result);
        setError(false);
      } catch {
        if (closed) return;
        setError(true);
      }
      timer = setTimeout(refresh, 2000);
    }

    refresh();
    return () => {
      closed = true;
      clearTimeout(timer);
    };
  }, []);

  return (
    <main>
      <h1>Predictive maintenance</h1>
      <Status prediction={prediction} last={readings.at(-1)} error={error} />
      <section className="charts">
        <SensorChart name="Temperature" sensor="temperature" scale={[50, 60, 70, 80, 90, 100]} readings={readings} />
        <SensorChart name="Vibration" sensor="vibration" scale={[0, 2, 4, 6, 8, 10]} readings={readings} />
        <SensorChart name="Pressure" sensor="pressure" scale={[4, 5, 6, 7, 8, 9]} readings={readings} />
      </section>
      <AlertHistory alerts={alerts} />
    </main>
  );
}
