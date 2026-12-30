export default function AlertHistory({ alerts }) {
  return (
    <section className="history">
      <h2>Alert history</h2>
      {alerts.length === 0 ? (
        <p>No alerts yet.</p>
      ) : (
        <div className="scroll">
          <table>
            <thead>
              <tr>
                <th>Time</th>
                <th>Machine</th>
                <th className="number">Probability</th>
                <th className="number">Temperature</th>
                <th className="number">Vibration</th>
                <th className="number">Pressure</th>
              </tr>
            </thead>
            <tbody>
              {alerts.map((alert) => (
                <tr key={alert.machine_id + alert.time}>
                  <td>{alert.time.replace("T", " ")}</td>
                  <td>{alert.machine_id}</td>
                  <td className="number">{Math.round(alert.probability * 100)}%</td>
                  <td className="number">{alert.temperature.toFixed(1)}</td>
                  <td className="number">{alert.vibration.toFixed(1)}</td>
                  <td className="number">{alert.pressure.toFixed(1)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
