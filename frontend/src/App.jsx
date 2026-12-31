import { useEffect, useState } from "react";
import AlertHistory from "./AlertHistory.jsx";
import { getAlerts, getMachines, getReadings } from "./api.js";
import MachineCard from "./MachineCard.jsx";
import SensorChart from "./SensorChart.jsx";

export default function App() {
  // State: when one of these changes, React redraws the page
  const [machines, setMachines] = useState([]);
  const [selected, setSelected] = useState("M1");
  const [readings, setReadings] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [error, setError] = useState(false);

  // Ask the backend for new data every 2 seconds.
  // [selected] at the end: start again when another machine is chosen
  useEffect(() => {
    let timer;
    let closed = false;

    async function refresh() {
      try {
        const [newMachines, newReadings, newAlerts] = await Promise.all([
          getMachines(),
          getReadings(selected),
          getAlerts(),
        ]);
        if (closed) return;
        setMachines(newMachines);
        setReadings(newReadings);
        setAlerts(newAlerts);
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
  }, [selected]);

  return (
    <main>
      <h1>Predictive maintenance</h1>
      {error && (
        <p className="message" role="alert">
          <strong>⚠ No connection.</strong> Check that the API and the database are running.
        </p>
      )}
      {!error && machines.length === 0 && (
        <p className="message">No readings yet. Start the simulator.</p>
      )}

      <section className="grid">
        {machines.map((machine) => (
          <MachineCard
            key={machine.machine_id}
            machine={machine}
            selected={machine.machine_id === selected}
            onSelect={() => setSelected(machine.machine_id)}
          />
        ))}
      </section>

      <h2 className="title">Sensors of {selected}</h2>
      <section className="grid">
        <SensorChart name="Temperature" sensor="temperature" scale={[50, 60, 70, 80, 90, 100]} readings={readings} />
        <SensorChart name="Vibration" sensor="vibration" scale={[0, 2, 4, 6, 8, 10]} readings={readings} />
        <SensorChart name="Pressure" sensor="pressure" scale={[4, 5, 6, 7, 8, 9]} readings={readings} />
      </section>
      <AlertHistory alerts={alerts} />
    </main>
  );
}
