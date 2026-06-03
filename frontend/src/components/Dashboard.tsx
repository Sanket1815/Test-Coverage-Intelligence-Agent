import { useEffect, useState } from 'react';
import axios from 'axios';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';
import JSONViewer from './JSONViewer';
import styles from './Dashboard.module.css';

interface ScanResult {
  scan_timestamp: string;
  repository: string;
  total_coverage_gaps_found: number;
  prod_errors_targeted: number;
  tests_written: number;
  pr_url: string;
  priority_queue: PriorityItem[];
}

interface PriorityItem {
  file: string;
  function: string;
  current_coverage: number;
  prod_errors_30d: number;
  error_type: string;
  test_written: boolean;
  estimated_error_reduction: string;
}

export default function Dashboard() {
  const [scans, setScans] = useState<ScanResult[]>([]);
  const [selected, setSelected] = useState<ScanResult | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    axios.get<ScanResult[]>('/scans')
      .then(r => { setScans(r.data); if (r.data.length) setSelected(r.data[0]); })
      .catch(() => setScans([]))
      .finally(() => setLoading(false));
  }, []);

  const chartData = scans.map(s => ({
    date: new Date(s.scan_timestamp).toLocaleDateString(),
    gaps: s.total_coverage_gaps_found,
    tests: s.tests_written,
  })).reverse();

  if (loading) return <p className={styles.muted}>Loading scan history…</p>;

  return (
    <div className={styles.root}>
      <h1 className={styles.heading}>Coverage Trend</h1>

      {chartData.length > 0 ? (
        <div className={styles.chart}>
          <ResponsiveContainer width="100%" height={220}>
            <LineChart data={chartData}>
              <CartesianGrid stroke="#2d3148" strokeDasharray="3 3" />
              <XAxis dataKey="date" stroke="#64748b" tick={{ fontSize: 12 }} />
              <YAxis stroke="#64748b" tick={{ fontSize: 12 }} />
              <Tooltip contentStyle={{ background: '#1a1d2e', border: '1px solid #2d3148' }} />
              <Line type="monotone" dataKey="gaps" stroke="#f87171" name="Gaps" dot={false} />
              <Line type="monotone" dataKey="tests" stroke="#34d399" name="Tests Written" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      ) : (
        <p className={styles.muted}>No scan history yet. Run a scan to populate the chart.</p>
      )}

      {selected && (
        <div className={styles.detail}>
          <h2 className={styles.subheading}>Latest Scan — {selected.repository}</h2>
          <div className={styles.stats}>
            <Stat label="Coverage Gaps" value={selected.total_coverage_gaps_found} />
            <Stat label="Errors Targeted" value={selected.prod_errors_targeted} />
            <Stat label="Tests Written" value={selected.tests_written} />
          </div>

          {selected.pr_url && (
            <p>MR: <a href={selected.pr_url} target="_blank" rel="noreferrer">{selected.pr_url}</a></p>
          )}

          <h3>Priority Queue</h3>
          <table className={styles.table}>
            <thead>
              <tr><th>File</th><th>Function</th><th>Coverage</th><th>Errors (30d)</th><th>Test</th></tr>
            </thead>
            <tbody>
              {selected.priority_queue.map((item, i) => (
                <tr key={i}>
                  <td><code>{item.file}</code></td>
                  <td><code>{item.function}</code></td>
                  <td>{item.current_coverage.toFixed(0)}%</td>
                  <td>{item.prod_errors_30d}</td>
                  <td>{item.test_written ? '✅' : '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>

          <h3>Raw JSON</h3>
          <JSONViewer data={selected} />
        </div>
      )}
    </div>
  );
}

function Stat({ label, value }: { label: string; value: number }) {
  return (
    <div className={styles.stat}>
      <span className={styles.statValue}>{value}</span>
      <span className={styles.statLabel}>{label}</span>
    </div>
  );
}
