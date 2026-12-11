import { useState } from 'react';
import type { FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../auth/AuthContext';
import { register } from '../api/auth';
import { ErrorMessage, extractErrorMessage } from '../components/common/ErrorMessage';

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [creating, setCreating] = useState(false);
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setIsSubmitting(true);
    try {
      if (creating) {
        await register(fullName.trim(), email.trim(), password);
        setCreating(false);
      }
      await login(email.trim(), password);
      navigate('/dashboard');
    } catch (err) {
      setError(extractErrorMessage(err, 'Could not sign in. Check your details and try again.'));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main className="auth-page">
      <section className="auth-story" aria-label="About MediSense">
        <a href="/login" className="brand-lockup"><span className="brand-mark">M</span><span>MediSense<span className="brand-period">.</span><small>YOUR REPORT WORKSPACE</small></span></a>
        <div className="auth-intro"><span className="section-index">READ. UNDERSTAND. RETURN.</span><h1>Your reports,<br /><em>in clear view.</em></h1><p>A place for your documents, the details inside them, and the questions you want to bring to your next conversation.</p></div>
        <div className="auth-index"><span>01 <b>Keep reports together</b></span><span>02 <b>Read with source excerpts</b></span><span>03 <b>Ask the document</b></span></div>
        <p className="auth-note">A reading and organizing tool. Always review the original report.</p>
      </section>
      <section className="auth-entry" aria-label="Account access">
        <div className="auth-form-wrap">
          <span className="section-index">YOUR PERSONAL ARCHIVE</span>
          <h2>{creating ? 'Make room for clarity.' : 'Welcome back.'}</h2>
          <p>{creating ? 'Create an account to start your report collection.' : 'Sign in to pick up where you left off.'}</p>
          <div className="auth-switch" aria-label="Account options">
            <button type="button" aria-pressed={!creating} disabled={isSubmitting} onClick={() => { setCreating(false); setError(null); }}>Log in</button>
            <button type="button" aria-pressed={creating} disabled={isSubmitting} onClick={() => { setCreating(true); setError(null); }}>Create account</button>
          </div>
          <form onSubmit={handleSubmit} className="auth-form">
            {error && <ErrorMessage message={error} />}
            {creating && <div><label htmlFor="full-name">Full name</label><input id="full-name" autoComplete="name" required minLength={3} maxLength={100} value={fullName} onChange={event => setFullName(event.target.value)} /></div>}
            <div><label htmlFor="email">Email</label><input id="email" type="email" autoComplete="email" required value={email} onChange={event => setEmail(event.target.value)} /></div>
            <div><label htmlFor="password">Password</label><input id="password" type="password" autoComplete={creating ? 'new-password' : 'current-password'} required minLength={creating ? 8 : undefined} maxLength={creating ? 50 : undefined} aria-describedby={creating ? 'password-help' : undefined} value={password} onChange={event => setPassword(event.target.value)} />{creating && <small id="password-help">Use 8–50 characters.</small>}</div>
            <button type="submit" className="auth-submit" disabled={isSubmitting}>{isSubmitting ? 'Opening your workspace…' : creating ? 'Create your workspace' : 'Log in to workspace'}<span aria-hidden="true">→</span></button>
          </form>
          <p className="auth-privacy">For a public demo, use the bundled synthetic report. Report text is sent to Gemini when you request a summary or an answer.</p>
        </div>
      </section>
    </main>
  );
}
