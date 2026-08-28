import { useState } from 'react';
import type { ChangeEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { uploadReport } from '../api/reports';
import { ErrorMessage, extractErrorMessage } from '../components/common/ErrorMessage';

const ALLOWED_EXTENSIONS = ['.pdf', '.png', '.jpg', '.jpeg'];

export function UploadPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [file, setFile] = useState<File | null>(null);
  const [validationError, setValidationError] = useState<string | null>(null);

  const mutation = useMutation({
    mutationFn: uploadReport,
    onSuccess: (report) => {
      queryClient.invalidateQueries({ queryKey: ['reports'] });
      queryClient.invalidateQueries({ queryKey: ['dashboard'] });
      navigate(`/reports/${report.id}`);
    },
  });

  function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    const selected = event.target.files?.[0] ?? null;
    setValidationError(null);

    if (selected) {
      const extension = `.${selected.name.split('.').pop()?.toLowerCase()}`;
      if (!ALLOWED_EXTENSIONS.includes(extension)) {
        setValidationError('Only PDF, PNG, JPG and JPEG files are allowed.');
        setFile(null);
        return;
      }
    }

    setFile(selected);
  }

  function handleSubmit() {
    if (file) {
      mutation.mutate(file);
    }
  }

  return (
    <div className="mx-auto max-w-lg space-y-4">
      <h1 className="text-2xl font-semibold text-slate-900">Upload a report</h1>

      {validationError && <ErrorMessage message={validationError} />}
      {mutation.isError && (
        <ErrorMessage message={extractErrorMessage(mutation.error, 'Upload failed.')} />
      )}

      <input
        type="file"
        accept={ALLOWED_EXTENSIONS.join(',')}
        onChange={handleFileChange}
        className="block w-full text-sm text-slate-600 file:mr-4 file:rounded-md file:border-0 file:bg-slate-900 file:px-4 file:py-2 file:text-sm file:font-medium file:text-white"
      />

      <button
        onClick={handleSubmit}
        disabled={!file || mutation.isPending}
        className="rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-50"
      >
        {mutation.isPending ? 'Uploading…' : 'Upload'}
      </button>
    </div>
  );
}
