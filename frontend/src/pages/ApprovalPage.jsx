import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { createPortal } from 'react-dom'
import toast from 'react-hot-toast'
import { CheckCircle2, XCircle, Clock, AlertTriangle, Trash2, Plus } from 'lucide-react'
import { approvalApi, uploadApi } from '@/services/api'
import styles from './ApprovalPage.module.css'

const TRIGGER_LABELS = {
  unsupported_tech:       { label: 'Unsupported Tech',    color: 'danger' },
  low_confidence:         { label: 'Low Confidence',       color: 'warning' },
  max_retry_exceeded:     { label: 'Max Retries',          color: 'warning' },
  ambiguous_requirements: { label: 'Ambiguous Req.',       color: 'accent' },
  security_critical:      { label: 'Security Critical',    color: 'danger' },
  manual:                 { label: 'Manual Review',        color: 'neutral' },
}

function getApprovalReason(approval) {
  const session = approval.session
  const analysis = session?.analysis_result
  const reason = approval.trigger_reason
  
  if (reason === 'unsupported_tech') {
    if (analysis?.validation?.message) {
      return analysis.validation.message
    }
    const unsupported = analysis?.validation?.unsupported || []
    if (unsupported.length > 0) {
      return `Unsupported technology detected: ${unsupported.map(u => `${u.tech} (${u.category})`).join(', ')}`
    }
    return 'Unsupported technology stack detected.'
  }
  if (reason === 'low_confidence') {
    return `AI generated questions confidence score (${session?.confidence_score || 'N/A'}) is below the required threshold (0.7).`
  }
  if (reason === 'max_retry_exceeded') {
    return `The confidence score remained below the threshold after reaching the maximum of 3 retries (Current confidence: ${session?.confidence_score || 'N/A'}).`
  }
  if (reason === 'ambiguous_requirements') {
    return 'The requirement analysis has detected high ambiguity.'
  }
  if (reason === 'security_critical') {
    return 'Contains security-critical components requiring manual override.'
  }
  return 'Flagged for manual review.'
}

export default function ApprovalPage() {
  const qc = useQueryClient()

  const { data, isLoading } = useQuery({
    queryKey: ['approvals', 'pending'],
    queryFn: () => approvalApi.listPending().then((r) => r.data),
    refetchInterval: 15_000,
  })

  const approveMutation = useMutation({
    mutationFn: ({ id, comments, manual_edits }) => approvalApi.approve(id, { comments, manual_edits }),
    onSuccess: () => { toast.success('Approved!'); qc.invalidateQueries(['approvals']) },
    onError: (err) => toast.error(err.response?.data?.error || 'Action failed'),
  })

  const rejectMutation = useMutation({
    mutationFn: ({ id, comments }) => approvalApi.reject(id, { comments }),
    onSuccess: () => { toast.success('Rejected'); qc.invalidateQueries(['approvals']) },
    onError: (err) => toast.error(err.response?.data?.error || 'Action failed'),
  })

  const pending = data?.pending || []

  return (
    <div className="fade-in">
      <div style={{ marginBottom: '1.5rem' }}>
        <h1>Human Approval Queue</h1>
        <p className="text-secondary">Review and approve flagged research sessions</p>
      </div>

      {isLoading && <div className="flex items-center justify-center" style={{ minHeight: 200 }}><span className="spinner" /></div>}

      {!isLoading && pending.length === 0 && (
        <div className="card text-center" style={{ padding: '3rem' }}>
          <CheckCircle2 size={48} style={{ color: 'var(--success)', marginBottom: '1rem', margin: '0 auto' }} />
          <p className="text-secondary">No pending approvals — all clear!</p>
        </div>
      )}

      {pending.map((approval) => (
        <ApprovalCard
          key={approval.id}
          approval={approval}
          onApprove={(comments, manual_edits) => approveMutation.mutate({ id: approval.id, comments, manual_edits })}
          onReject={(comments) => rejectMutation.mutate({ id: approval.id, comments })}
          loading={approveMutation.isPending || rejectMutation.isPending}
        />
      ))}
    </div>
  )
}

function ApprovalCard({ approval, onApprove, onReject, loading }) {
  const [comments, setComments] = useState('')
  const [showDetails, setShowDetails] = useState(false)
  const [modalContent, setModalContent] = useState(null)
  
  const trigger = TRIGGER_LABELS[approval.trigger_reason] || TRIGGER_LABELS.manual
  const session = approval.session
  const analysis = session?.analysis_result

  const [editedAnalysis, setEditedAnalysis] = useState(() => ({
    business_requirements: [...(analysis?.business_requirements || [])],
    functional_requirements: [...(analysis?.functional_requirements || [])],
    non_functional_requirements: [...(analysis?.non_functional_requirements || [])],
    missing_information: [...(analysis?.missing_information || [])],
  }))

  const handleDownload = async () => {
    if (!session || !session.id) return
    try {
      const response = await uploadApi.download(session.id)
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', session.document_name || `document_${session.id}.pdf`)
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    } catch (err) {
      console.error('Download failed', err)
      toast.error('PDF not available')
    }
  }

  const handleApprove = () => {
    const cleanAnalysis = {}
    Object.keys(editedAnalysis).forEach(key => {
      cleanAnalysis[key] = editedAnalysis[key]
        .map(item => item.trim())
        .filter(item => item !== '')
    })
    onApprove(comments, cleanAnalysis)
  }

  return (
    <div className="card" style={{ marginBottom: '1rem' }}>
      <div className={styles.cardHeader} style={{ cursor: 'pointer' }} onClick={() => setShowDetails(!showDetails)}>
        <div>
          <div className="flex items-center gap-2" style={{ marginBottom: '0.4rem' }}>
            <span className="text-secondary text-sm">Approval #{approval.id}</span>
            <span className={`badge badge-${trigger.color}`}>{trigger.label}</span>
            <span className="badge badge-warning"><Clock size={12} /> Pending</span>
          </div>
          <p className="text-secondary text-sm">
            Session #{approval.research_session_id} &nbsp;·&nbsp;
            {new Date(approval.created_at).toLocaleString()}
          </p>
        </div>
        <div className="flex items-center gap-4">
          <button className="btn btn-sm btn-ghost" onClick={(e) => { e.stopPropagation(); setShowDetails(!showDetails) }}>
            {showDetails ? 'Hide Details' : 'View Details'}
          </button>
          <AlertTriangle size={24} style={{ color: 'var(--warning)' }} />
        </div>
      </div>

      {showDetails && session && (
        <div style={{ marginTop: '1.5rem', paddingTop: '1.5rem', borderTop: '1px solid var(--border)' }}>
          
          {/* AI approval flag reason block */}
          <div style={{ 
            background: 'var(--bg-elevated)', 
            border: '1px solid var(--border)', 
            padding: '1.25rem', 
            borderRadius: 'var(--radius-md)', 
            marginBottom: '1.5rem',
            display: 'flex',
            alignItems: 'flex-start',
            gap: '0.75rem'
          }}>
            <AlertTriangle size={20} style={{ color: 'var(--warning)', flexShrink: 0, marginTop: '0.15rem' }} />
            <div>
              <h4 style={{ margin: 0, fontWeight: 600 }}>AI Approval Flag Reason</h4>
              <p style={{ margin: '0.25rem 0 0 0', fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                {getApprovalReason(approval)}
              </p>
            </div>
          </div>

          <h3 style={{ marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            Document:{' '}
            <span 
              onClick={handleDownload} 
              style={{ color: 'var(--primary-light)', cursor: 'pointer', textDecoration: 'underline' }}
            >
              {session.document_name}
            </span>
          </h3>
          
          {analysis ? (
            <div className="grid-2" style={{ marginBottom: '1.5rem' }}>
              <div 
                className="card-elevated" 
                style={{ padding: '1rem', borderRadius: 'var(--radius-md)', cursor: 'pointer', border: '1px solid var(--border)' }}
                onClick={() => setModalContent({ key: 'business_requirements', title: 'Business Requirements' })}
              >
                <h4 className="text-primary">Business Requirements</h4>
                <p className="text-sm text-secondary mt-1">
                  {editedAnalysis.business_requirements.length} item{editedAnalysis.business_requirements.length !== 1 ? 's' : ''} (Click to edit)
                </p>
              </div>
              <div 
                className="card-elevated" 
                style={{ padding: '1rem', borderRadius: 'var(--radius-md)', cursor: 'pointer', border: '1px solid var(--border)' }}
                onClick={() => setModalContent({ key: 'functional_requirements', title: 'Functional Requirements' })}
              >
                <h4 className="text-success">Functional Requirements</h4>
                <p className="text-sm text-secondary mt-1">
                  {editedAnalysis.functional_requirements.length} item{editedAnalysis.functional_requirements.length !== 1 ? 's' : ''} (Click to edit)
                </p>
              </div>
              <div 
                className="card-elevated" 
                style={{ padding: '1rem', borderRadius: 'var(--radius-md)', cursor: 'pointer', border: '1px solid var(--border)' }}
                onClick={() => setModalContent({ key: 'non_functional_requirements', title: 'Non-Functional Requirements' })}
              >
                <h4 className="text-accent">Non-Functional Requirements</h4>
                <p className="text-sm text-secondary mt-1">
                  {editedAnalysis.non_functional_requirements.length} item{editedAnalysis.non_functional_requirements.length !== 1 ? 's' : ''} (Click to edit)
                </p>
              </div>
              <div 
                className="card-elevated" 
                style={{ padding: '1rem', borderRadius: 'var(--radius-md)', cursor: 'pointer', border: '1px solid var(--border)' }}
                onClick={() => setModalContent({ key: 'missing_information', title: 'Missing Information' })}
              >
                <h4 className="text-warning">Missing Information</h4>
                <p className="text-sm text-secondary mt-1">
                  {editedAnalysis.missing_information.length} item{editedAnalysis.missing_information.length !== 1 ? 's' : ''} (Click to edit)
                </p>
              </div>
            </div>
          ) : (
            <p className="text-secondary">No analysis data available.</p>
          )}
          
          <div className="form-group" style={{ marginTop: '1rem' }}>
            <label>Reviewer Comments</label>
            <textarea className="input" style={{ minHeight: '80px' }}
              placeholder="Add your review notes…"
              value={comments} onChange={(e) => setComments(e.target.value)} />
          </div>

          <div className="flex gap-2" style={{ marginTop: '1rem' }}>
            <button className="btn btn-success" disabled={loading} onClick={handleApprove}>
              <CheckCircle2 size={16} /> Approve
            </button>
            <button className="btn btn-danger" disabled={loading} onClick={() => onReject(comments)}>
              <XCircle size={16} /> Reject
            </button>
          </div>
        </div>
      )}
      
      {!showDetails && (
        <div style={{ marginTop: '1rem' }}>
           <p className="text-muted text-sm">Click "View Details" to expand full analysis, document context, and take action.</p>
        </div>
      )}

      {/* Modal for detailed view & editing */}
      {modalContent && createPortal(
        <div style={{
          position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, 
          backgroundColor: 'rgba(0,0,0,0.7)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 9999
        }} onClick={() => setModalContent(null)}>
          <div style={{
            background: 'var(--bg-card)', padding: '2rem', borderRadius: 'var(--radius-lg)', 
            maxWidth: '600px', width: '90%', maxHeight: '80vh', overflowY: 'auto', border: '1px solid var(--border)',
            boxShadow: 'var(--shadow-lg)'
          }} onClick={e => e.stopPropagation()}>
            <div className="flex justify-between items-center" style={{ marginBottom: '1.5rem' }}>
              <h3>Edit {modalContent.title}</h3>
              <button className="btn btn-sm btn-ghost" onClick={() => setModalContent(null)}><XCircle size={20} /></button>
            </div>
            
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', marginBottom: '1.5rem' }}>
              {(editedAnalysis[modalContent.key] || []).map((item, idx) => (
                <div key={idx} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <input 
                    type="text" 
                    className="input" 
                    value={item} 
                    onChange={(e) => {
                      const updatedItems = [...editedAnalysis[modalContent.key]]
                      updatedItems[idx] = e.target.value
                      setEditedAnalysis({
                        ...editedAnalysis,
                        [modalContent.key]: updatedItems
                      })
                    }}
                    placeholder="Enter requirement..."
                    style={{ flexGrow: 1 }}
                  />
                  <button 
                    className="btn btn-sm btn-ghost" 
                    onClick={() => {
                      const updatedItems = editedAnalysis[modalContent.key].filter((_, i) => i !== idx)
                      setEditedAnalysis({
                        ...editedAnalysis,
                        [modalContent.key]: updatedItems
                      })
                    }}
                    style={{ color: 'var(--danger)', padding: '0.25rem' }}
                    title="Delete item"
                  >
                    <Trash2 size={18} />
                  </button>
                </div>
              ))}
              
              {(!editedAnalysis[modalContent.key] || editedAnalysis[modalContent.key].length === 0) && (
                <p className="text-secondary text-sm">No items in this category.</p>
              )}
            </div>

            <div className="flex justify-between items-center" style={{ borderTop: '1px solid var(--border)', paddingTop: '1rem' }}>
              <button 
                className="btn btn-sm btn-ghost" 
                onClick={() => {
                  const updatedItems = [...(editedAnalysis[modalContent.key] || []), '']
                  setEditedAnalysis({
                    ...editedAnalysis,
                    [modalContent.key]: updatedItems
                  })
                }}
                style={{ display: 'flex', alignItems: 'center', gap: '0.25rem' }}
              >
                <Plus size={16} /> Add Item
              </button>
              <button 
                className="btn btn-primary btn-sm" 
                onClick={() => setModalContent(null)}
              >
                Done
              </button>
            </div>
          </div>
        </div>,
        document.body
      )}
    </div>
  )
}
