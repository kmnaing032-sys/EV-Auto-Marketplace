import { AlertCircle } from 'lucide-react';

export default function ErrorMessage({
  title = 'Something went wrong',
  message,
  className = '',
}) {
  if (!message) return null;

  return (
    <div
      role="alert"
      className={`flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-[#DC2626] ${className}`}
    >
      <AlertCircle className="mt-0.5 h-5 w-5 shrink-0" aria-hidden="true" />
      <div>
        {title && <p className="font-semibold">{title}</p>}
        <p className="mt-0.5">{message}</p>
      </div>
    </div>
  );
}
