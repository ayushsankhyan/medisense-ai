import { useState } from 'react';
import type { FormEvent } from 'react';
import { useAskAboutReport, useChat } from '../../hooks/useChat';
import { ErrorMessage, extractErrorMessage } from '../common/ErrorMessage';
import { LoadingSpinner } from '../common/LoadingSpinner';

export function ReportChat({ reportId }: { reportId: number }) {
  const [question, setQuestion] = useState('');
  const messagesQuery = useChat(reportId, true);
  const askMutation = useAskAboutReport(reportId);

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = question.trim();
    if (!trimmed || askMutation.isPending) return;
    askMutation.mutate(trimmed, { onSuccess: () => setQuestion('') });
  }

  return (
    <section className="space-y-4 rounded-lg border border-slate-200 bg-white p-4 sm:p-6">
      <div>
        <h2 className="text-lg font-semibold text-slate-900">Ask about this report</h2>
        <p className="mt-1 text-sm text-slate-600">Answers use the extracted report text and include page references.</p>
      </div>
      {messagesQuery.isLoading && <LoadingSpinner />}
      {messagesQuery.isError && <ErrorMessage message="Could not load this report's chat history." />}
      <div className="max-h-[28rem] space-y-3 overflow-y-auto" aria-live="polite">
        {messagesQuery.data?.length === 0 && !askMutation.isPending && (
          <p className="rounded-md bg-slate-50 p-3 text-sm text-slate-600">Ask a question about a result, date, or recommendation in this report.</p>
        )}
        {messagesQuery.data?.map((message) => (
          <article key={message.id} className="rounded-md bg-slate-50 p-3">
            <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-slate-500">
              {message.role === 'user' ? 'You' : 'MediSense'}
            </p>
            <p className="whitespace-pre-wrap text-sm leading-6 text-slate-800">{message.content}</p>
            {message.sources.map((source, index) => (
              <details key={`${message.id}-${source.page_number}-${index}`} className="mt-2 rounded border border-slate-200 bg-white p-2">
                <summary className="cursor-pointer text-sm font-medium text-blue-800">Source · page {source.page_number}</summary>
                <p className="mt-2 border-l-2 border-blue-200 pl-3 text-sm text-slate-600">{source.excerpt}</p>
              </details>
            ))}
          </article>
        ))}
        {askMutation.isPending && <p className="text-sm text-slate-500">Searching the report for evidence…</p>}
      </div>
      {askMutation.isError && <ErrorMessage message={extractErrorMessage(askMutation.error, 'Could not answer that question.')} />}
      <form onSubmit={submit} className="flex flex-col gap-2 sm:flex-row">
        <label className="sr-only" htmlFor="report-question">Question about report</label>
        <input
          id="report-question"
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          maxLength={2000}
          placeholder="Ask a question about this report"
          className="min-w-0 flex-1 rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-200"
        />
        <button
          type="submit"
          disabled={!question.trim() || askMutation.isPending}
          className="rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50"
        >
          {askMutation.isPending ? 'Answering…' : 'Ask'}
        </button>
      </form>
      <p className="text-xs leading-5 text-slate-500">For information only; this is not a diagnosis. Discuss health decisions with a qualified clinician.</p>
    </section>
  );
}
