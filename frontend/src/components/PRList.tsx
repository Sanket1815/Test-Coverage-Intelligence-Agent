import styles from './PRList.module.css';

export default function PRList() {
  return (
    <div className={styles.root}>
      <h1 className={styles.heading}>TestGuard Pull Requests</h1>
      <p className={styles.muted}>
        All MRs opened by TestGuard are listed here. They require human review before merging.
      </p>
      <p className={styles.muted}>
        Connect your GitLab token and run a scan to see MRs appear here.
      </p>
    </div>
  );
}
