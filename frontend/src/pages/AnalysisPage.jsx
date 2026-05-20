import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { Brain, RefreshCw, CheckCircle2, AlertTriangle, ArrowRight } from 'lucide-react'
import { analyzeApi } from '@/services/api'
import styles from './AnalysisPage.module.css'

const STATUS_BADGE = {
  pending:           'badge-neutral',
  analyzing:         'badge-primary',
  retrying:          'badge-warning',
  validating:        'badge-primary',
  awaiting_approval: 'badge-warning',
  questioning:       'badge-success',
  completed:         'badge-success',
  failed:            'badge-danger',
  rejected:          'badge-danger',
}

export default function AnalysisPage() {
  const { sessionId } = useParams()
  const navigate = useNavigate()

  const { data: analysisData, isLoading } = useQuery({
    queryKey: ['analysis', sessionId],
    queryFn: () => analyzeApi.getAnalysis(sessionId).then((r) => r.data),
    enabled: !!sessionId,
  })

  const analyzeMutation = useMutation({
    mutationFn: () => analyzeApi.analyze(sessionId),
    onSuccess: ({ data }) => {
      toast.success('Analysis complete!')
      if (data.needs_human_approval) toast('Sent for human approval', { icon: '👤' })
    },
    onError: (err) => toast.error(err.response?.data?.error || 'Analysis failed'),
  })

  const session = analysisData?.session
  const analysis = analysisData?.analysis

  if (isLoading) return <div className="flex items-center justify-center" style={{ minHeight: 300 }}><span className="spinner" /></div>

  return (
    <div className="fade-in">
      <div className={styles.header}>
        <div>
          <h1>Requirement Analysis</h1>
          <p className="text-secondary">Session #{sessionId} — {session?.document_name}</p>
        </div>
        {session && (
          <span className={`badge ${STATUS_BADGE[session.status] || 'badge-neutral'}`}>
            {session.status?.replace(/_/g, ' ')}
          </span>
        )}
      </div>

      {/* Confidence Score */}
      {session && (
        <div className={`card ${styles.confidenceCard}`}>
          <div className={styles.scoreRow}>
            <div>
              <p className="text-secondary text-sm">Confidence Score</p>
              <p className={styles.scoreVal}>{(session.confidence_score * 100).toFixed(0)}%</p>
            </div>
            <div>
              <p className="text-secondary text-sm">Retry Count</p>
              <p className={styles.scoreVal}>{session.retry_count} / 3</p>
            </div>
            <div>
              <p className="text-secondary text-sm">Tech Stack Validated</p>
              <p className={styles.scoreVal}>
                {session.tech_stack_validated
                  ? <><CheckCircle2 size={20} style={{ color: 'var(--success)' }} /> Supported</>
                  : <><AlertTriangle size={20} style={{ color: 'var(--warning)' }} /> Needs Review</>}
              </p>
            </div>
          </div>
          <div className="progress-bar" style={{ marginTop: '1rem' }}>
            <div className="progress-fill" style={{ width: `${session.confidence_score * 100}%` }} />
          </div>
        </div>
      )}

      {/* Rejection / Failure UI */}
      {session?.status === 'rejected' && (
        <div className="card text-center" style={{ padding: '3rem', border: '1px solid var(--danger)', marginBottom: '1.5rem' }}>
          <AlertTriangle size={48} style={{ color: 'var(--danger)', marginBottom: '1rem' }} />
          <h3 style={{ color: 'var(--danger)' }}>Project Rejected</h3>
          <p className="text-secondary" style={{ marginTop: '0.75rem', whiteSpace: 'pre-wrap', lineHeight: '1.5' }}>
            {session.failure_reason || "This requirements document is not within the supported software/IT domain."}
          </p>
        </div>
      )}

      {session?.status === 'failed' && (
        <div className="card text-center" style={{ padding: '3rem', border: '1px solid var(--danger)', marginBottom: '1.5rem' }}>
          <AlertTriangle size={48} style={{ color: 'var(--danger)', marginBottom: '1rem' }} />
          <h3 style={{ color: 'var(--danger)' }}>Analysis Failed</h3>
          <p className="text-secondary" style={{ marginTop: '0.75rem', whiteSpace: 'pre-wrap', lineHeight: '1.5' }}>
            {session.failure_reason || "An error occurred during analysis. Please try again."}
          </p>
        </div>
      )}

      {/* Run analysis button */}
      {(session?.status === 'pending') && (
        <button className="btn btn-primary btn-lg" style={{ marginBottom: '1.5rem' }}
          onClick={() => analyzeMutation.mutate()}
          disabled={analyzeMutation.isPending}>
          {analyzeMutation.isPending
            ? <><span className="spinner" /> Analyzing…</>
            : <><Brain size={18} /> Run AI Analysis</>}
        </button>
      )}

      {/* Analysis result */}
      {analysis && (
        <div className={styles.results}>
          <TechStackCard analysis={analysis} />
          <RequirementsList label="Business Requirements" items={analysis.business_requirements} color="primary" />
          <RequirementsList label="Functional Requirements" items={analysis.functional_requirements} color="success" />
          <RequirementsList label="Non-Functional Requirements" items={analysis.non_functional_requirements} color="accent" />
          <RequirementsList label="Missing Information" items={analysis.missing_information} color="warning" icon="⚠️" />
          <RequirementsList label="Ambiguities" items={analysis.ambiguities} color="danger" icon="❓" />

          {/* Next step */}
          {session?.status === 'questioning' && (
            <button className="btn btn-primary btn-lg" onClick={() => navigate(`/questions/${sessionId}`)}>
              <ArrowRight size={18} /> Generate Questions
            </button>
          )}
        </div>
      )}
    </div>
  )
}

function TechStackCard({ analysis }) {
  const items = [
    { label: 'Frontend',  value: analysis.frontend },
    { label: 'Backend',   value: analysis.backend },
    { label: 'Database',  value: analysis.database },
    { label: 'Cloud',     value: analysis.cloud },
    { label: 'Project',   value: analysis.project_type },
  ].filter((i) => i.value)

  return (
    <div className="card" style={{ marginBottom: '1rem' }}>
      <h3 style={{ marginBottom: '1rem' }}>🛠 Tech Stack</h3>
      <div className="grid-3" style={{ gap: '0.75rem' }}>
        {items.map((i) => (
          <div key={i.label} style={{ background: 'var(--bg-elevated)', padding: '0.75rem', borderRadius: 'var(--radius-md)' }}>
            <p className="text-muted text-xs" style={{ marginBottom: '0.25rem' }}>{i.label}</p>
            <p style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{i.value}</p>
          </div>
        ))}
      </div>
    </div>
  )
}

function RequirementsList({ label, items, color, icon }) {
  if (!items || items.length === 0) return null
  return (
    <div className="card" style={{ marginBottom: '1rem' }}>
      <h3 style={{ marginBottom: '0.75rem' }}>{icon} {label} <span className={`badge badge-${color}`} style={{ fontSize: '0.7rem', marginLeft: '0.5rem' }}>{items.length}</span></h3>
      <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
        {items.map((item, i) => (
          <li key={i} style={{ display: 'flex', gap: '0.5rem', alignItems: 'flex-start', color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
            <span style={{ color: `var(--${color})`, marginTop: '2px' }}>•</span>
            {item}
          </li>
        ))}
      </ul>
    </div>
  )
}
