import { useState } from 'react';
import axios from 'axios';
import JSONViewer from './JSONViewer';
import styles from './ManualScan.module.css';

export default function ManualScan() {
  const [projectId, setProjectId] = useState('');
  const [result, setResult] = useState<unknown>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleScan = async () => {
    if (!projectId.trim()) { setError('Enter a GitLab project ID.'); return; }
    setLoading(true);
    setError('');
    try {
      const res = await axios.post('/scan/manual', { project_id: Number(projectId) });
      setResult(res.data);
    } catch (e: unknown) {
      setError(String(e));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={styles.root}>
      <h1 className={styles.heading}>Manual Scan</h1>
      <p className={styles.muted}>Trigger a full TestGuard scan for a specific GitLab project.</p>

      <div className={styles.form}>
        <input
          className={styles.input}
          type="number"
          placeholder="GitLab Project ID"
          value={projectId}
          onChange={e => setProjectId(e.target.value)}
        />
        <button className={styles.btn} onClick={handleScan} disabled={loading}>
          {loading ? 'Scanning…' : '▶ Run Scan'}
        </button>
      </div>

      {error && <p className={styles.error}>{error}</p>}
      {result && <JSONViewer data={result} />}
    </div>
  );
}
