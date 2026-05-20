import { useParams } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { FileDown, FileText } from 'lucide-react'
import { exportApi } from '@/services/api'

function triggerDownload(blob, filename) {
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url; a.download = filename; a.click()
  URL.revokeObjectURL(url)
}

export default function ExportPage() {
  const { sessionId } = useParams()

  const pdfMutation = useMutation({
    mutationFn: () => exportApi.downloadPdf(sessionId),
    onSuccess: ({ data }) => { triggerDownload(data, `questionnaire_${sessionId}.pdf`); toast.success('PDF downloaded!') },
    onError: () => toast.error('PDF export failed'),
  })

  const docxMutation = useMutation({
    mutationFn: () => exportApi.downloadDocx(sessionId),
    onSuccess: ({ data }) => { triggerDownload(data, `questionnaire_${sessionId}.docx`); toast.success('DOCX downloaded!') },
    onError: () => toast.error('DOCX export failed'),
  })

  return (
    <div className="fade-in">
      <div style={{ marginBottom: '2rem' }}>
        <h1>Export Questionnaire</h1>
        <p className="text-secondary">Session #{sessionId} — Download your completed questionnaire</p>
      </div>
      <div className="grid-2" style={{ maxWidth: 600 }}>
        <div className="card text-center" style={{ padding: '2.5rem 1.5rem' }}>
          <FileText size={48} style={{ color: 'var(--danger)', marginBottom: '1rem' }} />
          <h3 style={{ marginBottom: '0.5rem' }}>PDF Document</h3>
          <p className="text-secondary text-sm" style={{ marginBottom: '1.5rem' }}>Styled with headers, branding, and section dividers</p>
          <button className="btn btn-danger btn-full" onClick={() => pdfMutation.mutate()} disabled={pdfMutation.isPending}>
            {pdfMutation.isPending ? <><span className="spinner" /> Generating…</> : <><FileDown size={16} /> Download PDF</>}
          </button>
        </div>
        <div className="card text-center" style={{ padding: '2.5rem 1.5rem' }}>
          <FileText size={48} style={{ color: 'var(--primary)', marginBottom: '1rem' }} />
          <h3 style={{ marginBottom: '0.5rem' }}>Word Document</h3>
          <p className="text-secondary text-sm" style={{ marginBottom: '1.5rem' }}>Structured tables with headings and editable formatting</p>
          <button className="btn btn-primary btn-full" onClick={() => docxMutation.mutate()} disabled={docxMutation.isPending}>
            {docxMutation.isPending ? <><span className="spinner" /> Generating…</> : <><FileDown size={16} /> Download DOCX</>}
          </button>
        </div>
      </div>
    </div>
  )
}
