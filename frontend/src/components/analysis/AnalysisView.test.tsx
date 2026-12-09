import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { AnalysisView } from './AnalysisView';
import type { AIAnalysisResponse } from '../../types/api';

const baseAnalysis: AIAnalysisResponse = {
  id: 1,
  report_id: 1,
  status: 'COMPLETED',
  summary: 'All values normal.',
  key_findings: ['Finding A'],
  risk_flags: [],
  recommendations: ['Recommendation A'],
  limitations: [],
  disclaimer: 'This is not a medical diagnosis. Consult a professional.',
  error_message: null,
  started_at: null,
  completed_at: null,
};

describe('AnalysisView', () => {
  it('always renders the disclaimer when analysis completed', () => {
    render(<AnalysisView analysis={baseAnalysis} />);
    expect(screen.getByText(baseAnalysis.disclaimer)).toBeInTheDocument();
  });

  it('always renders the disclaimer even when analysis failed', () => {
    const failed: AIAnalysisResponse = {
      ...baseAnalysis,
      status: 'FAILED',
      summary: null,
      key_findings: null,
      risk_flags: null,
      recommendations: null,
      limitations: null,
      error_message: 'AI analysis failed for this report.',
    };

    render(<AnalysisView analysis={failed} />);
    expect(screen.getByText(failed.disclaimer)).toBeInTheDocument();
    expect(screen.getByText(failed.error_message!)).toBeInTheDocument();
  });

  it('renders risk flags when present', () => {
    const withFlags: AIAnalysisResponse = {
      ...baseAnalysis,
      risk_flags: ['Elevated glucose'],
    };

    render(<AnalysisView analysis={withFlags} />);
    expect(screen.getByText('Elevated glucose')).toBeInTheDocument();
  });
});
