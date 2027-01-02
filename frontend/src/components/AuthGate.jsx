
import React, { useEffect, useState } from 'react';
import {
  login,
  register,
  getMe,
  getBusinesses,
  createBusiness,
  clearSession
} from '../services/api.js';

export default function AuthGate({ children }) {
  const [ready, setReady] = useState(false);
  const [user, setUser] = useState(null);
  const [businesses, setBusinesses] = useState([]);
  const [businessId, setBusinessId] = useState(
    localStorage.getItem('resolvex_business_id') || ''
  );
  const [mode, setMode] = useState('login');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  async function loadSession() {
    try {
      const me = await getMe();
      setUser(me);

      const list = await getBusinesses();
      setBusinesses(list);
    } catch {
      clearSession();
      setUser(null);
    } finally {
      setReady(true);
    }
  }

  useEffect(() => {
    if (localStorage.getItem('resolvex_access_token')) {
      loadSession();
    } else {
      setReady(true);
    }
  }, []);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError('');

    const fd = new FormData(e.currentTarget);

    try {
      if (mode === 'register') {
        await register({
          first_name: fd.get('first_name'),
          last_name: fd.get('last_name'),
          email: fd.get('email'),
          password: fd.get('password'),
          business_name: fd.get('business_name')
        });

        setMode('login');
        setError('Account created successfully. Please sign in.');
      } else {
        await login(fd.get('email'), fd.get('password'));
        await loadSession();
      }
    } catch (err) {
      setError(err.message || 'Registration failed.');
    } finally {
      setBusy(false);
    }
  }

  async function addBusiness(e) {
    e.preventDefault();
    setBusy(true);
    setError('');

    const fd = new FormData(e.currentTarget);

    try {
      const b = await createBusiness({
        name: fd.get('name'),
        business_type: fd.get('business_type'),
        support_email: fd.get('support_email')
      });

      const list = await getBusinesses();
      setBusinesses(list);
      chooseBusiness(b.id);
    } catch (err) {
      setError(err.message || 'Business creation failed.');
    } finally {
      setBusy(false);
    }
  }

  function chooseBusiness(id) {
    setBusinessId(id);
    localStorage.setItem('resolvex_business_id', id);
  }

  function logout() {
    clearSession();
    setUser(null);
    setBusinesses([]);
    setBusinessId('');
  }

  if (!ready) {
    return (
      <div className="auth-screen">
        <div className="auth-card">Loading ResolveX AI...</div>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="auth-screen">
        <form className="auth-card" onSubmit={submit}>
          <div className="auth-brand">
            ResolveX <span>AI</span>
          </div>

          <h2>
            {mode === 'login'
              ? 'Welcome back'
              : 'Create your account'}
          </h2>

          <p>Sign in to your business support workspace.</p>

          {error && (
            <div className="error-message" role="alert">
              {error}
            </div>
          )}

          {mode === 'register' && (
            <>
              <div className="auth-row">
                <input
                  name="first_name"
                  placeholder="First name"
                  required
                />

                <input
                  name="last_name"
                  placeholder="Last name"
                  required
                />
              </div>

              <input
                name="business_name"
                placeholder="Business name"
                required
              />
            </>
          )}

          <input
            name="email"
            type="email"
            placeholder="Work email"
            required
          />

          <input
            name="password"
            type="password"
            placeholder="Password"
            minLength="8"
            required
          />

          <button disabled={busy}>
            {busy
              ? 'Please wait...'
              : mode === 'login'
                ? 'Sign in'
                : 'Create account'}
          </button>

          <button
            type="button"
            className="auth-link"
            onClick={() => {
              setMode(mode === 'login' ? 'register' : 'login');
              setError('');
            }}
          >
            {mode === 'login'
              ? 'Create a new account'
              : 'Already have an account? Sign in'}
          </button>
        </form>
      </div>
    );
  }

  if (
    !businessId ||
    !businesses.some(b => b.id === businessId)
  ) {
    return (
      <div className="auth-screen">
        <div className="auth-card">
          <div className="auth-brand">
            ResolveX <span>AI</span>
          </div>

          <h2>Select your business</h2>
          <p>Choose a workspace or register a new business.</p>

          {businesses.map(b => (
            <button
              className="business-choice"
              key={b.id}
              onClick={() => chooseBusiness(b.id)}
            >
              {b.name} <small>{b.role}</small>
            </button>
          ))}

          <form onSubmit={addBusiness} className="business-form">
            <h3>Create business</h3>

            <input name="name" placeholder="Business name" required />

            <input
              name="business_type"
              placeholder="Business type (e.g. Retail, Healthcare)"
            />

            <input
              name="support_email"
              type="email"
              placeholder="Support email"
            />

            <button disabled={busy}>
              {busy ? 'Creating...' : 'Create business workspace'}
            </button>
          </form>

          {error && (
            <div className="error-message" role="alert">
              {error}
            </div>
          )}

          <button className="auth-link" onClick={logout}>
            Sign out
          </button>
        </div>
      </div>
    );
  }

  return (
    <>
      {React.cloneElement(children, {
        activeBusinessId: businessId,
        activeBusiness: businesses.find(b => b.id === businessId),
        currentUser: user,
        onLogout: logout
      })}
    </>
  );
}
