import { useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Upload, Brain, MessageSquare, CheckSquare, FileDown, Clock, TrendingUp, Activity } from 'lucide-react'
import { useAuthStore } from '@/store/authStore'
import { approvalApi } from '@/services/api'
import styles from './DashboardPage.module.css'

const WORKFLOW_STEPS = [
  { icon: Upload,        label: 'Upload',    desc: 'Upload PDF, DOCX, or paste text',     to: '/upload',   color: '#4361ee' },
  { icon: Brain,         label: 'Analyze',   desc: 'AI extracts & scores requirements',   to: null,        color: '#7b2d8b' },
  { icon: MessageSquare, label: 'Questions', desc: 'Generate intelligent questionnaire',  to: null,        color: '#f72585' },
  { icon: CheckSquare,   label: 'Approve',   desc: 'Human review when needed',            to: '/approval', color: '#ffd166' },
  { icon: FileDown,      label: 'Export',    desc: 'Download PDF / DOCX report',          to: null,        color: '#06d6a0' },
]

export default function DashboardPage() {
  const { user } = useAuthStore()
  const navigate = useNavigate()

  const { data: approvalData } = useQuery({
    queryKey: ['approvals', 'pending'],
    queryFn: () => approvalApi.listPending().then((r) => r.data),
    retry: false,
  })

  const pendingCount = approvalData?.total ?? 0

  return (
    <div className="fade-in">
      {/* Hero */}
      <div className={styles.hero}>
        <div>
          <h1>Welcome back, <span className={styles.name}>{user?.name?.split(' ')[0]}</span> 👋</h1>
          <p className="text-secondary">AI-powered research agent — analyze requirements, generate questions, export docs.</p>
        </div>
        <button className="btn btn-primary btn-lg" onClick={() => navigate('/upload')}>
          <Upload size={18} /> New Analysis
        </button>
      </div>

      {/* Stats row */}
      <div className="grid-4" style={{ marginBottom: '2rem' }}>
        <StatCard icon={Activity}    label="Sessions"        value="—"          color="primary" />
        <StatCard icon={TrendingUp}  label="Avg Confidence"  value="—"          color="success" />
        <StatCard icon={Clock}       label="Pending Approvals" value={pendingCount} color={pendingCount > 0 ? 'warning' : 'success'} />
        <StatCard icon={FileDown}    label="Exports"          value="—"          color="accent" />
      </div>

      {/* Workflow pipeline */}
      <div className="card" style={{ marginBottom: '2rem' }}>
        <h3 style={{ marginBottom: '1.25rem' }}>🔄 AI Workflow Pipeline</h3>
        <div className={styles.pipeline}>
          {WORKFLOW_STEPS.map((step, i) => (
            <div key={step.label} className={styles.pipelineStep}>
              <div className={styles.stepCard} onClick={() => step.to && navigate(step.to)}
                style={{ cursor: step.to ? 'pointer' : 'default', '--step-color': step.color }}>
                <div className={styles.stepIcon} style={{ background: `${step.color}22`, border: `1px solid ${step.color}44` }}>
                  <step.icon size={22} style={{ color: step.color }} />
                </div>
                <p className={styles.stepLabel}>{step.label}</p>
                <p className={styles.stepDesc}>{step.desc}</p>
              </div>
              {i < WORKFLOW_STEPS.length - 1 && <div className={styles.arrow}>→</div>}
            </div>
          ))}
        </div>
      </div>

      {/* Quick actions */}
      <div className="grid-2">
        <div className="card">
          <h3 style={{ marginBottom: '1rem' }}>⚡ Quick Actions</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.625rem' }}>
            <button className="btn btn-primary btn-full" onClick={() => navigate('/upload')}>
              <Upload size={16} /> Upload New Document
            </button>
            <button className="btn btn-outline btn-full" onClick={() => navigate('/approval')}>
              <CheckSquare size={16} /> Review Approvals {pendingCount > 0 && <span className="badge badge-warning">{pendingCount}</span>}
            </button>
          </div>
        </div>
        <div className="card">
          <h3 style={{ marginBottom: '1rem' }}>📋 Account</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            {[['Name', user?.name], ['Email', user?.email], ['Role', user?.role]].map(([k, v]) => (
              <div key={k} className="flex justify-between">
                <span className="text-secondary text-sm">{k}</span>
                <span style={{ fontSize: '0.875rem', fontWeight: 500, textTransform: 'capitalize' }}>{v}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

function StatCard({ icon: Icon, label, value, color }) {
  return (
    <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
      <div className="flex justify-between items-center">
        <p className="text-secondary text-sm">{label}</p>
        <div style={{ background: `rgba(var(--${color}-rgb, 67,97,238), 0.12)`, padding: '0.4rem', borderRadius: '8px' }}>
          <Icon size={16} style={{ color: `var(--${color})` }} />
        </div>
      </div>
      <p style={{ fontSize: '1.75rem', fontWeight: 700, color: 'var(--text-primary)' }}>{value}</p>
    </div>
  )
}
