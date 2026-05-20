import { Outlet } from 'react-router-dom'
import { Bot } from 'lucide-react'
import styles from './AuthLayout.module.css'

export default function AuthLayout() {
  return (
    <div className={styles.wrapper}>
      <div className={styles.brand}>
        <Bot size={40} className={styles.brandIcon} />
        <h1>Research Agent</h1>
        <p>AI-powered requirements analysis & questionnaire generation</p>
      </div>
      <div className={styles.card}>
        <Outlet />
      </div>
    </div>
  )
}
