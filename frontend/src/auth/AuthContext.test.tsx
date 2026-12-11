import { describe, expect, it } from 'vitest';
import { act, render, screen, waitFor } from '@testing-library/react';
import { http, HttpResponse } from 'msw';
import { AuthProvider, useAuth } from './AuthContext';
import { apiClient } from '../api/client';
import { server } from '../test/server';

function Probe() {
  const { isAuthenticated, logout } = useAuth();
  return (
    <div>
      <span data-testid="auth-state">{isAuthenticated ? 'authenticated' : 'anonymous'}</span>
      <button onClick={logout}>logout</button>
    </div>
  );
}

describe('AuthContext', () => {
  it('starts unauthenticated when no token is stored', () => {
    localStorage.clear();
    render(
      <AuthProvider>
        <Probe />
      </AuthProvider>,
    );

    expect(screen.getByTestId('auth-state')).toHaveTextContent('anonymous');
  });

  it('reflects a previously stored token as authenticated on load', () => {
    localStorage.setItem('medisense_access_token', 'stored-token');
    render(
      <AuthProvider>
        <Probe />
      </AuthProvider>,
    );

    expect(screen.getByTestId('auth-state')).toHaveTextContent('authenticated');
    localStorage.clear();
  });

  it('clears the token from storage on logout', async () => {
    localStorage.setItem('medisense_access_token', 'stored-token');
    render(
      <AuthProvider>
        <Probe />
      </AuthProvider>,
    );

    await act(async () => {
      screen.getByRole('button', { name: 'logout' }).click();
    });

    expect(screen.getByTestId('auth-state')).toHaveTextContent('anonymous');
    expect(localStorage.getItem('medisense_access_token')).toBeNull();
  });

  it('clears the session when the API client reports 401', async () => {
    server.use(
      http.get('http://localhost:8000/api/test-401', () =>
        HttpResponse.json({ detail: 'Not authenticated' }, { status: 401 }),
      ),
    );

    localStorage.setItem('medisense_access_token', 'stored-token');
    render(
      <AuthProvider>
        <Probe />
      </AuthProvider>,
    );

    expect(screen.getByTestId('auth-state')).toHaveTextContent('authenticated');

    await act(async () => {
      await apiClient.get('/api/test-401').catch(() => undefined);
    });

    await waitFor(() => {
      expect(screen.getByTestId('auth-state')).toHaveTextContent('anonymous');
    });
    expect(localStorage.getItem('medisense_access_token')).toBeNull();
  });
});
