export default function Status({ prediction, last, error }) {
  if (error) {
    return (
      <p className="status">
        <strong>⚠ No connection.</strong> Check that the API and the database are running.
      </p>
    );
  }
  if (!prediction) {
    return <p className="status">No readings yet. Start the consumer and the simulator.</p>;
  }

  const percent = Math.round(prediction.failure_probability * 100);
  return (
    <div className={prediction.alert ? "status alert" : "status ok"} role="status">
      <strong>{prediction.alert ? "✖ Machine about to fail" : "✔ Machine OK"}</strong>
      <span>Failure probability: {percent}%</span>
      <span className="muted">Last reading: {last.time.replace("T", " ")}</span>
    </div>
  );
}
