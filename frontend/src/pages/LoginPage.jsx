import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { Mail, Lock, LogIn } from 'lucide-react'
import { authApi } from '@/services/api'
import { useAuthStore } from '@/store/authStore'

export default function LoginPage() {
  const [form, setForm] = useState({ email: '', password: '' })
  const [errors, setErrors] = useState({})
  const navigate = useNavigate()
  const setAuth = useAuthStore((s) => s.setAuth)

  const { mutate, isPending } = useMutation({
    mutationFn: authApi.login,
    onSuccess: ({ data }) => {
      setAuth(data.user, data.access_token)
      toast.success(`Welcome back, ${data.user.name}!`)
      navigate('/dashboard')
    },
    onError: (err) => {
      toast.error(err.response?.data?.error || 'Login failed')
      setErrors((prev) => ({ ...prev, general: 'Username or password is invalid' }))
    },
  })

  const handleSubmit = (e) => {
    e.preventDefault()
    
    // Custom validation
    const newErrors = {}
    if (!form.email.trim()) newErrors.email = 'This field is required'
    if (!form.password) newErrors.password = 'This field is required'
    
    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors)
      return
    }
    
    setErrors({})
    mutate(form)
  }

  return (
    <div className="fade-in">
      <h2 style={{ marginBottom: '0.25rem' }}>Welcome back</h2>
      <p className="text-secondary text-sm" style={{ marginBottom: '1.75rem' }}>
        Sign in to your account
      </p>

      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <div className="form-group">
          <label htmlFor="email">Username or Email</label>
          <div style={{ position: 'relative' }}>
            <Mail size={16} style={{ position: 'absolute', left: '0.875rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input
              id="email"
              type="text"
              className="input"
              style={{ paddingLeft: '2.5rem', borderColor: errors.email ? 'var(--danger)' : undefined }}
              placeholder="Username or you@example.com"
              value={form.email}
              onChange={(e) => {
                setForm({ ...form, email: e.target.value })
                if (errors.email || errors.general) setErrors({ ...errors, email: '', general: '' })
              }}
            />
          </div>
          {errors.email && <span style={{ color: 'var(--danger)', fontSize: '0.75rem' }}>{errors.email}</span>}
        </div>

        <div className="form-group">
          <label htmlFor="password">Password</label>
          <div style={{ position: 'relative' }}>
            <Lock size={16} style={{ position: 'absolute', left: '0.875rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input
              id="password"
              type="password"
              className="input"
              style={{ paddingLeft: '2.5rem', borderColor: errors.password ? 'var(--danger)' : undefined }}
              placeholder="••••••••"
              value={form.password}
              onChange={(e) => {
                setForm({ ...form, password: e.target.value })
                if (errors.password || errors.general) setErrors({ ...errors, password: '', general: '' })
              }}
            />
          </div>
          {errors.password && <span style={{ color: 'var(--danger)', fontSize: '0.75rem' }}>{errors.password}</span>}
          {errors.general && <span style={{ color: 'var(--danger)', fontSize: '0.75rem', marginTop: '0.25rem' }}>{errors.general}</span>}
        </div>

        <button type="submit" className="btn btn-primary btn-full btn-lg" disabled={isPending} style={{ marginTop: '0.5rem' }}>
          {isPending ? <><span className="spinner" /> Signing in…</> : <><LogIn size={18} /> Sign In</>}
        </button>
      </form>

      <p className="text-center text-secondary text-sm" style={{ marginTop: '1.5rem' }}>
        Don't have an account?{' '}
        <Link to="/signup" style={{ color: 'var(--primary-light)', fontWeight: 600 }}>Create one</Link>
      </p>
    </div>
  )
}
