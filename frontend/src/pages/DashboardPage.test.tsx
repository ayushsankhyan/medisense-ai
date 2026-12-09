import { describe, expect, it } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import { DashboardPage } from './DashboardPage';
import { renderWithProviders } from '../test/test-utils';

describe('DashboardPage', () => {
  it('shows a loading state, then renders the archive and recent summaries', async () => {
    localStorage.setItem('medisense_access_token', 'fake-jwt-token');
    render(renderWithProviders(<DashboardPage />));

    expect(screen.getByRole('status')).toBeInTheDocument();

    await waitFor(() => {
      expect(screen.getByText('reports in your archive')).toBeInTheDocument();
    });

    expect(screen.getByText('03')).toBeInTheDocument();
    expect(screen.getAllByText('report.pdf').length).toBeGreaterThan(0);
    expect(screen.getByText('All values normal.')).toBeInTheDocument();

    localStorage.clear();
  });
});
