import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { User, Mail, Lock, UserPlus } from 'lucide-react'
import { authApi } from '@/services/api'
import { useAuthStore } from '@/store/authStore'

const ROLES = [
  { value: 'researcher', label: 'Researcher' },
  { value: 'reviewer',   label: 'Reviewer' },
  { value: 'admin',      label: 'Admin' },
]

export default function SignupPage() {
  const [form, setForm] = useState({ name: '', email: '', password: '', role: 'researcher' })
  const navigate = useNavigate()
  const setAuth = useAuthStore((s) => s.setAuth)

  const { mutate, isPending } = useMutation({
    mutationFn: authApi.register,
    onSuccess: ({ data }) => {
      setAuth(data.user, data.access_token)
      toast.success('Account created!')
      navigate('/dashboard')
    },
    onError: (err) => toast.error(err.response?.data?.error || 'Registration failed'),
  })

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  return (
    <div className="fade-in">
      <h2 style={{ marginBottom: '0.25rem' }}>Create account</h2>
      <p className="text-secondary text-sm" style={{ marginBottom: '1.75rem' }}>
        Start your research workflow
      </p>

      <form onSubmit={(e) => { e.preventDefault(); mutate(form) }}
        style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>

        <div className="form-group">
          <label>Full name</label>
          <div style={{ position: 'relative' }}>
            <User size={16} style={{ position: 'absolute', left: '0.875rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input className="input" style={{ paddingLeft: '2.5rem' }} placeholder="Jane Smith" value={form.name} onChange={set('name')} required />
          </div>
        </div>

        <div className="form-group">
          <label>Email address</label>
          <div style={{ position: 'relative' }}>
            <Mail size={16} style={{ position: 'absolute', left: '0.875rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input type="email" className="input" style={{ paddingLeft: '2.5rem' }} placeholder="you@example.com" value={form.email} onChange={set('email')} required />
          </div>
        </div>

        <div className="form-group">
          <label>Password</label>
          <div style={{ position: 'relative' }}>
            <Lock size={16} style={{ position: 'absolute', left: '0.875rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input type="password" className="input" style={{ paddingLeft: '2.5rem' }} placeholder="••••••••" value={form.password} onChange={set('password')} required minLength={6} />
          </div>
        </div>

        <div className="form-group">
          <label>Role</label>
          <select className="input" value={form.role} onChange={set('role')}>
            {ROLES.map((r) => <option key={r.value} value={r.value}>{r.label}</option>)}
          </select>
        </div>

        <button type="submit" className="btn btn-primary btn-full btn-lg" disabled={isPending} style={{ marginTop: '0.5rem' }}>
          {isPending ? <><span className="spinner" /> Creating…</> : <><UserPlus size={18} /> Create Account</>}
        </button>
      </form>

      <p className="text-center text-secondary text-sm" style={{ marginTop: '1.5rem' }}>
        Already have an account?{' '}
        <Link to="/login" style={{ color: 'var(--primary-light)', fontWeight: 600 }}>Sign in</Link>
      </p>
    </div>
  )
}
