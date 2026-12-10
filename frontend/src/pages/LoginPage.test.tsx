import { describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { LoginPage } from './LoginPage';
import { renderWithProviders } from '../test/test-utils';

describe('LoginPage', () => {
  it('logs in successfully and stores the token without logging it', async () => {
    const consoleSpy = vi.spyOn(console, 'log');
    const user = userEvent.setup();

    render(renderWithProviders(<LoginPage />));

    await user.type(screen.getByLabelText(/email/i), 'user@example.com');
    await user.type(screen.getByLabelText(/password/i), 'correct');
    await user.click(screen.getByRole('button', { name: /log in to workspace/i }));

    await waitFor(() => {
      expect(localStorage.getItem('medisense_access_token')).toBe('fake-jwt-token');
    });

    const loggedAnything = consoleSpy.mock.calls.some((call) =>
      call.some((arg) => typeof arg === 'string' && arg.includes('fake-jwt-token')),
    );
    expect(loggedAnything).toBe(false);

    consoleSpy.mockRestore();
    localStorage.clear();
  });

  it('shows an error message on invalid credentials', async () => {
    const user = userEvent.setup();

    render(renderWithProviders(<LoginPage />));

    await user.type(screen.getByLabelText(/email/i), 'user@example.com');
    await user.type(screen.getByLabelText(/password/i), 'wrong-password');
    await user.click(screen.getByRole('button', { name: /log in to workspace/i }));

    expect(await screen.findByText(/invalid email or password/i)).toBeInTheDocument();
    expect(localStorage.getItem('medisense_access_token')).toBeNull();
  });
});
