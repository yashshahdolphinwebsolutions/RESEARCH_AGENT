import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import { createPortal } from 'react-dom'
import { useNavigate } from 'react-router-dom'
import { CheckCircle2, XCircle, Clock, AlertTriangle, FileText } from 'lucide-react'
import toast from 'react-hot-toast'
import { approvalApi, uploadApi } from '@/services/api'
import styles from './ApprovalPage.module.css'

export default function HistoryPage() {
  const { data, isLoading } = useQuery({
    queryKey: ['approvals', 'history'],
    queryFn: () => approvalApi.listHistory().then((r) => r.data),
  })

  const history = data?.history || []

  return (
    <div className="fade-in">
      <div style={{ marginBottom: '1.5rem' }}>
        <h1>Approval History</h1>
        <p className="text-secondary">View resolved approvals (Approved or Rejected)</p>
      </div>

      {isLoading && <div className="flex items-center justify-center" style={{ minHeight: 200 }}><span className="spinner" /></div>}

      {!isLoading && history.length === 0 && (
        <div className="card text-center" style={{ padding: '3rem' }}>
          <FileText size={48} style={{ color: 'var(--text-muted)', marginBottom: '1rem', margin: '0 auto' }} />
          <p className="text-secondary">No history found.</p>
        </div>
      )}

      {history.map((approval) => (
        <HistoryCard key={approval.id} approval={approval} />
      ))}
    </div>
  )
}

function HistoryCard({ approval }) {
  const navigate = useNavigate()
  const [showDetails, setShowDetails] = useState(false)
  const [modalContent, setModalContent] = useState(null) // { title, items }
  const session = approval.session
  const analysis = session?.analysis_result
  
  const isApproved = approval.status === 'approved'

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

  return (
    <div className="card" style={{ marginBottom: '1rem' }}>
      <div className={styles.cardHeader} style={{ cursor: 'pointer' }} onClick={() => setShowDetails(!showDetails)}>
        <div>
          <div className="flex items-center gap-2" style={{ marginBottom: '0.4rem' }}>
            <span className="text-secondary text-sm">Approval #{approval.id}</span>
            <span className={`badge ${isApproved ? 'badge-success' : 'badge-danger'}`}>
              {isApproved ? 'Approved' : 'Rejected'}
            </span>
            <span className="text-muted text-xs">Trigger: {approval.trigger_reason}</span>
          </div>
          <p className="text-secondary text-sm">
            Session #{approval.research_session_id} &nbsp;·&nbsp;
            Resolved: {new Date(approval.approved_at || approval.updated_at).toLocaleString()}
          </p>
        </div>
        <div className="flex items-center gap-4">
          {isApproved && session && (
            <button className="btn btn-sm btn-primary" onClick={(e) => { e.stopPropagation(); navigate(`/questions/${session.id}`) }}>
              View Questions
            </button>
          )}
          <button className="btn btn-sm btn-ghost" onClick={(e) => { e.stopPropagation(); setShowDetails(!showDetails) }}>
            {showDetails ? 'Hide Details' : 'View Details'}
          </button>
          {isApproved ? (
            <CheckCircle2 size={24} style={{ color: 'var(--success)' }} />
          ) : (
             <XCircle size={24} style={{ color: 'var(--danger)' }} />
          )}
        </div>
      </div>

      {showDetails && session && (
        <div style={{ marginTop: '1.5rem', paddingTop: '1.5rem', borderTop: '1px solid var(--border)' }}>
          
          <div style={{ background: 'var(--bg-elevated)', padding: '1rem', borderRadius: 'var(--radius-md)', marginBottom: '1.5rem' }}>
            <h4 style={{ marginBottom: '0.5rem' }}>
              {approval.trigger_reason === 'non_tech' ? 'Rejection Reason' : 'Reviewer Comments'}
            </h4>
            <p className="text-secondary">{approval.comments || 'No comments provided.'}</p>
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
                onClick={() => setModalContent({ title: 'Business Requirements', items: analysis.business_requirements })}
              >
                <h4 className="text-primary">Business Requirements</h4>
                <p className="text-sm text-secondary mt-1">Click to view details</p>
              </div>
              <div 
                className="card-elevated" 
                style={{ padding: '1rem', borderRadius: 'var(--radius-md)', cursor: 'pointer', border: '1px solid var(--border)' }}
                onClick={() => setModalContent({ title: 'Functional Requirements', items: analysis.functional_requirements })}
              >
                <h4 className="text-success">Functional Requirements</h4>
                <p className="text-sm text-secondary mt-1">Click to view details</p>
              </div>
              <div 
                className="card-elevated" 
                style={{ padding: '1rem', borderRadius: 'var(--radius-md)', cursor: 'pointer', border: '1px solid var(--border)' }}
                onClick={() => setModalContent({ title: 'Non-Functional Requirements', items: analysis.non_functional_requirements })}
              >
                <h4 className="text-accent">Non-Functional Requirements</h4>
                <p className="text-sm text-secondary mt-1">Click to view details</p>
              </div>
              <div 
                className="card-elevated" 
                style={{ padding: '1rem', borderRadius: 'var(--radius-md)', cursor: 'pointer', border: '1px solid var(--border)' }}
                onClick={() => setModalContent({ title: 'Missing Information', items: analysis.missing_information })}
              >
                <h4 className="text-warning">Missing Information</h4>
                <p className="text-sm text-secondary mt-1">Click to view details</p>
              </div>
            </div>
          ) : (
            <p className="text-secondary">No analysis data available.</p>
          )}
        </div>
      )}
      
      {!showDetails && (
        <div style={{ marginTop: '1rem' }}>
           <p className="text-muted text-sm">Click "View Details" to expand full history and reviewer comments.</p>
        </div>
      )}

      {/* Modal for detailed view */}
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
              <h3>{modalContent.title}</h3>
              <button className="btn btn-sm btn-ghost" onClick={() => setModalContent(null)}><XCircle size={20} /></button>
            </div>
            {modalContent.items && modalContent.items.length > 0 ? (
              <ul className="text-sm text-secondary" style={{ paddingLeft: '1.5rem', listStyle: 'disc' }}>
                {modalContent.items.map((r, i) => <li key={i} style={{ marginBottom: '0.5rem' }}>{r}</li>)}
              </ul>
            ) : (
              <p className="text-secondary">No items available.</p>
            )}
          </div>
        </div>,
        document.body
      )}
    </div>
  )
}
