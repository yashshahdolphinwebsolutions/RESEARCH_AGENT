import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { MessageSquare, Zap, FileDown, ChevronDown } from 'lucide-react'
import { questionApi } from '@/services/api'
import { useState } from 'react'
import styles from './QuestionsPage.module.css'

const CATEGORY_COLORS = {
  business:       'primary',
  technical:      'accent',
  infrastructure: 'warning',
  security:       'danger',
  scalability:    'success',
  integration:    'primary',
  compliance:     'warning',
  clarification:  'neutral',
}

export default function QuestionsPage() {
  const { sessionId } = useParams()
  const navigate = useNavigate()
  const qc = useQueryClient()

  const { data, isLoading } = useQuery({
    queryKey: ['questions', sessionId],
    queryFn: () => questionApi.getQuestions(sessionId).then((r) => r.data),
  })

  const generateMutation = useMutation({
    mutationFn: () => questionApi.generate(sessionId),
    onSuccess: () => { toast.success('Questions generated!'); qc.invalidateQueries(['questions', sessionId]) },
    onError: (err) => toast.error(err.response?.data?.error || 'Generation failed'),
  })

  const questions = data?.questions || []
  const grouped = questions.reduce((acc, q) => {
    acc[q.category] = acc[q.category] || []
    acc[q.category].push(q)
    return acc
  }, {})

  if (isLoading) return <div className="flex items-center justify-center" style={{ minHeight: 300 }}><span className="spinner" /></div>

  return (
    <div className="fade-in">
      <div className={styles.header}>
        <div>
          <h1>Requirements Questionnaire</h1>
          <p className="text-secondary">Session #{sessionId} — {questions.length} questions generated</p>
        </div>
        <div className="flex gap-2">
          <button className="btn btn-outline" onClick={() => generateMutation.mutate()} disabled={generateMutation.isPending}>
            {generateMutation.isPending ? <><span className="spinner" /> Generating…</> : <><Zap size={16} /> Generate</>}
          </button>
          {questions.length > 0 && (
            <button className="btn btn-primary" onClick={() => navigate(`/export/${sessionId}`)}>
              <FileDown size={16} /> Export
            </button>
          )}
        </div>
      </div>

      {generateMutation.isPending ? (
        <div className="card text-center" style={{ padding: '5rem' }}>
          <span className="spinner" style={{ width: '3rem', height: '3rem', margin: '0 auto 1.5rem auto', display: 'block' }} />
          <h3>Generating Questionnaire...</h3>
          <p className="text-secondary" style={{ marginTop: '0.75rem' }}>
            AI is analyzing the project requirements to craft standard and clarifying questions. This may take up to a minute.
          </p>
        </div>
      ) : questions.length === 0 ? (
        <div className="card text-center" style={{ padding: '3rem' }}>
          <MessageSquare size={48} style={{ color: 'var(--text-muted)', marginBottom: '1rem' }} />
          <p className="text-secondary">No questions yet. Click Generate to create your questionnaire.</p>
        </div>
      ) : (
        Object.entries(grouped).map(([category, qs]) => (
          <CategorySection key={category} category={category} questions={qs} />
        ))
      )}
    </div>
  )
}

function CategorySection({ category, questions }) {
  const [open, setOpen] = useState(true)
  const qc = useQueryClient()
  const color = CATEGORY_COLORS[category] || 'neutral'

  const answerMutation = useMutation({
    mutationFn: ({ id, answer }) => questionApi.updateAnswer(id, answer),
    onSuccess: () => qc.invalidateQueries(['questions']),
  })

  return (
    <div className="card" style={{ marginBottom: '1rem' }}>
      <button className={styles.categoryHeader} onClick={() => setOpen(!open)}>
        <div className="flex items-center gap-2">
          <span className={`badge badge-${color}`}>{category}</span>
          <span className="text-secondary text-sm">{questions.length} questions</span>
        </div>
        <ChevronDown size={18} style={{ transform: open ? 'rotate(180deg)' : '', transition: 'transform 0.2s', color: 'var(--text-muted)' }} />
      </button>

      {open && (
        <div className={styles.questionList}>
          {questions.map((q, i) => (
            <div key={q.id} className={styles.questionItem}>
              <div className={styles.qNum}>{i + 1}</div>
              <div className={styles.qBody}>
                <p className={styles.qText}>{q.question}</p>
                <div className="flex items-center gap-2" style={{ marginTop: '0.4rem' }}>
                  <span className={`badge badge-${color}`} style={{ fontSize: '0.65rem' }}>
                    conf: {(q.confidence * 100).toFixed(0)}%
                  </span>
                  {q.is_required && <span className="badge badge-danger" style={{ fontSize: '0.65rem' }}>required</span>}
                </div>
                <textarea
                  className="input"
                  style={{ marginTop: '0.75rem', minHeight: '70px', fontSize: '0.875rem' }}
                  placeholder="Enter answer…"
                  defaultValue={q.answer || ''}
                  onBlur={(e) => {
                    if (e.target.value !== q.answer)
                      answerMutation.mutate({ id: q.id, answer: e.target.value })
                  }}
                />
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
