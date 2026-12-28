import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

const clock = (time) => time.slice(11, 19); // 2026-12-28T13:27:22 -> 13:27:22

export default function SensorChart({ name, sensor, scale, readings }) {
  const last = readings.at(-1);
  return (
    <article>
      <h2>{name}</h2>
      <p className="value">{last ? last[sensor].toFixed(1) : "–"}</p>
      <ResponsiveContainer width="100%" height={200}>
        <LineChart data={readings} margin={{ top: 8, right: 8, bottom: 0, left: 0 }}>
          <CartesianGrid vertical={false} stroke="var(--grid)" />
          <XAxis dataKey="time" tickFormatter={clock} minTickGap={50} stroke="var(--grid)" tick={{ fill: "var(--muted)", fontSize: 12 }} />
          <YAxis domain={[scale[0], scale.at(-1)]} ticks={scale} interval={0} width={32} axisLine={false} tickLine={false} tick={{ fill: "var(--muted)", fontSize: 12 }} />
          <Tooltip
            labelFormatter={clock}
            formatter={(value) => [value.toFixed(2), name]}
            contentStyle={{ background: "var(--surface)", border: "1px solid var(--grid)", borderRadius: 6 }}
            itemStyle={{ color: "var(--text)" }}
          />
          <Line dataKey={sensor} stroke="var(--line)" strokeWidth={2} dot={false} isAnimationActive={false} />
        </LineChart>
      </ResponsiveContainer>
    </article>
  );
}
