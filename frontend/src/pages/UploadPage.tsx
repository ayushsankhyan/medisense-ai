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
    <div className="upload-page">
      <span className="section-index">PERSONAL ARCHIVE / ADD DOCUMENT</span>
      <h1 className="med-page-title">Bring the report<br /><em>into clear view.</em></h1>
      <p className="upload-intro">
        Upload a PDF or image. Native PDF text is extracted directly; scanned pages and images use OCR.
        Files are limited to 20 MB.
      </p>

      {validationError && <ErrorMessage message={validationError} />}
      {mutation.isError && (
        <ErrorMessage message={extractErrorMessage(mutation.error, 'Upload failed.')} />
      )}

      <label className="file-drop" htmlFor="medical-report-file"><span className="file-drop-mark">＋</span><strong>{file ? file.name : 'Choose a report to add'}</strong><span>PDF, PNG or JPG · up to 20 MB</span><input
        id="medical-report-file"
        type="file"
        accept={ALLOWED_EXTENSIONS.join(',')}
        onChange={handleFileChange}
        aria-label="Choose a medical report PDF or image"
        className="file-input"
      /></label>

      {file && <p className="text-sm text-slate-600">Selected: {file.name} · {(file.size / (1024 * 1024)).toFixed(1)} MB</p>}

      <button
        onClick={handleSubmit}
        disabled={!file || mutation.isPending}
        className="upload-cta upload-submit"
      >
        {mutation.isPending ? 'Uploading…' : 'Upload'}
      </button>
    </div>
  );
}
