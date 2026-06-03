import { useState } from 'react';
import Dashboard from './components/Dashboard';
import PRList from './components/PRList';
import ManualScan from './components/ManualScan';
import styles from './App.module.css';

type Tab = 'dashboard' | 'prs' | 'scan';

export default function App() {
  const [tab, setTab] = useState<Tab>('dashboard');

  return (
    <div className={styles.shell}>
      <header className={styles.header}>
        <span className={styles.logo}>🛡️ TestGuard</span>
        <nav className={styles.nav}>
          <button className={tab === 'dashboard' ? styles.active : ''} onClick={() => setTab('dashboard')}>Dashboard</button>
          <button className={tab === 'prs' ? styles.active : ''} onClick={() => setTab('prs')}>PRs</button>
          <button className={tab === 'scan' ? styles.active : ''} onClick={() => setTab('scan')}>Manual Scan</button>
        </nav>
      </header>

      <main className={styles.main}>
        {tab === 'dashboard' && <Dashboard />}
        {tab === 'prs' && <PRList />}
        {tab === 'scan' && <ManualScan />}
      </main>
    </div>
  );
}
