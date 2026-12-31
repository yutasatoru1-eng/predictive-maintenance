export default function MachineCard({ machine, selected, onSelect }) {
  const percent = Math.round(machine.failure_probability * 100);
  return (
    <button
      className={machine.alert ? "machine alert" : "machine ok"}
      aria-pressed={selected}
      onClick={onSelect}
    >
      <span className="name">{machine.machine_id}</span>
      <strong>{machine.alert ? "✖ About to fail" : "✔ OK"}</strong>
      <span>Failure probability: {percent}%</span>
      <span className="muted">Last reading: {machine.time.replace("T", " ")}</span>
    </button>
  );
}
