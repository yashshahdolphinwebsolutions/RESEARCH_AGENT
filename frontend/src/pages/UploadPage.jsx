import { useCallback, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useDropzone } from 'react-dropzone'
import { useMutation } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { Upload, FileText, Type, ArrowRight, CheckCircle2 } from 'lucide-react'
import { uploadApi } from '@/services/api'
import styles from './UploadPage.module.css'

const ACCEPTED_TYPES = { 'application/pdf': ['.pdf'], 'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'], 'text/plain': ['.txt'] }

export default function UploadPage() {
  const navigate = useNavigate()
  const [mode, setMode] = useState('file')  // 'file' | 'text'
  const [manualText, setManualText] = useState('')
  const [uploadedFile, setUploadedFile] = useState(null)

  const uploadFileMutation = useMutation({
    mutationFn: (file) => uploadApi.uploadFile(file),
    onSuccess: ({ data }) => {
      toast.success('File uploaded and text extracted!')
      navigate(`/analysis/${data.session.id}`)
    },
    onError: (err) => toast.error(err.response?.data?.error || 'Upload failed'),
  })

  const uploadTextMutation = useMutation({
    mutationFn: (text) => uploadApi.uploadText(text),
    onSuccess: ({ data }) => {
      toast.success('Requirements submitted!')
      navigate(`/analysis/${data.session.id}`)
    },
    onError: (err) => toast.error(err.response?.data?.error || 'Submission failed'),
  })

  const onDrop = useCallback((accepted) => {
    if (accepted.length > 0) setUploadedFile(accepted[0])
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop, accept: ACCEPTED_TYPES, maxFiles: 1, maxSize: 16 * 1024 * 1024,
    onDropRejected: (e) => toast.error(e[0]?.errors[0]?.message || 'File rejected'),
  })

  const isPending = uploadFileMutation.isPending || uploadTextMutation.isPending

  const handleSubmit = () => {
    if (mode === 'file') {
      if (!uploadedFile) return toast.error('Please select a file first')
      uploadFileMutation.mutate(uploadedFile)
    } else {
      if (manualText.trim().length < 50) return toast.error('Please enter at least 50 characters')
      uploadTextMutation.mutate(manualText.trim())
    }
  }

  return (
    <div className="fade-in">
      <div style={{ marginBottom: '2rem' }}>
        <h1>Upload Requirements</h1>
        <p className="text-secondary">Upload a document or paste your requirements to begin AI analysis</p>
      </div>

      {/* Mode toggle */}
      <div className={styles.modeToggle}>
        <button className={`${styles.modeBtn} ${mode === 'file' ? styles.active : ''}`} onClick={() => setMode('file')}>
          <FileText size={16} /> File Upload
        </button>
        <button className={`${styles.modeBtn} ${mode === 'text' ? styles.active : ''}`} onClick={() => setMode('text')}>
          <Type size={16} /> Manual Text
        </button>
      </div>

      {mode === 'file' ? (
        <div>
          <div {...getRootProps()} className={`${styles.dropzone} ${isDragActive ? styles.active : ''} ${uploadedFile ? styles.hasFile : ''}`}>
            <input {...getInputProps()} />
            {uploadedFile ? (
              <div className={styles.fileInfo}>
                <CheckCircle2 size={40} style={{ color: 'var(--success)' }} />
                <p className={styles.fileName}>{uploadedFile.name}</p>
                <p className="text-muted text-sm">{(uploadedFile.size / 1024).toFixed(1)} KB</p>
                <button className="btn btn-ghost btn-sm" onClick={(e) => { e.stopPropagation(); setUploadedFile(null) }}>Remove</button>
              </div>
            ) : (
              <div className={styles.dropPrompt}>
                <Upload size={40} style={{ color: isDragActive ? 'var(--primary)' : 'var(--text-muted)' }} />
                <p>{isDragActive ? 'Drop it here!' : 'Drag & drop your file here'}</p>
                <p className="text-muted text-sm">or click to browse • PDF, DOCX, TXT • max 16MB</p>
              </div>
            )}
          </div>
        </div>
      ) : (
        <div className="form-group">
          <label>Requirements Text</label>
          <textarea
            className="input"
            style={{ minHeight: '300px' }}
            placeholder="Paste your project requirements here…&#10;&#10;Example:&#10;We need an e-commerce platform with React frontend, Node.js backend, PostgreSQL database hosted on AWS. The system should support 10,000 concurrent users..."
            value={manualText}
            onChange={(e) => setManualText(e.target.value)}
          />
          <p className="text-muted text-xs" style={{ marginTop: '0.4rem' }}>
            {manualText.length} characters {manualText.length < 50 && '(minimum 50)'}
          </p>
        </div>
      )}

      <button
        className="btn btn-primary btn-lg"
        style={{ marginTop: '1.5rem' }}
        onClick={handleSubmit}
        disabled={isPending}
      >
        {isPending
          ? <><span className="spinner" /> Processing…</>
          : <><ArrowRight size={18} /> Analyze Requirements</>
        }
      </button>
    </div>
  )
}
