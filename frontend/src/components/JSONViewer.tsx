import styles from './JSONViewer.module.css';

interface Props {
  data: unknown;
}

export default function JSONViewer({ data }: Props) {
  return (
    <pre className={styles.pre}>
      {JSON.stringify(data, null, 2)}
    </pre>
  );
}
