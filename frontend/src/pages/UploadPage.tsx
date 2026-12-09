import { useState } from 'react';
import type { ChangeEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { uploadReport } from '../api/reports';
import { ErrorMessage, extractErrorMessage } from '../components/common/ErrorMessage';

const ALLOWED_EXTENSIONS = ['.pdf', '.png', '.jpg', '.jpeg'];
const MAX_FILE_BYTES = 20 * 1024 * 1024;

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
      if (selected.size > MAX_FILE_BYTES) {
        setValidationError('Files must be 20 MB or smaller.');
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
    <div className="mx-auto max-w-2xl space-y-5">
      <h1 className="text-2xl font-semibold text-slate-900">Upload a report</h1>
      <p className="text-sm leading-6 text-slate-600">
        Upload a PDF or image. Native PDF text is extracted directly; scanned pages and images use OCR.
        Files are limited to 20 MB.
      </p>

      {validationError && <ErrorMessage message={validationError} />}
      {mutation.isError && (
        <ErrorMessage message={extractErrorMessage(mutation.error, 'Upload failed.')} />
      )}

      <input
        type="file"
        accept={ALLOWED_EXTENSIONS.join(',')}
        onChange={handleFileChange}
        aria-label="Choose a medical report PDF or image"
        className="block w-full text-sm text-slate-600 file:mr-4 file:rounded-md file:border-0 file:bg-slate-900 file:px-4 file:py-2 file:text-sm file:font-medium file:text-white"
      />

      {file && <p className="text-sm text-slate-600">Selected: {file.name} · {(file.size / (1024 * 1024)).toFixed(1)} MB</p>}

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
