import { Loader2 } from 'lucide-react';

export default function LoadingSpinner({
  size = 'md',
  label = 'Loading...',
  className = '',
}) {
  const sizes = {
    sm: 'h-4 w-4',
    md: 'h-8 w-8',
    lg: 'h-12 w-12',
  };

  return (
    <div
      className={`flex flex-col items-center justify-center gap-3 py-8 ${className}`}
      role="status"
      aria-live="polite"
    >
      <Loader2
        className={`animate-spin text-[#2563EB] ${sizes[size] || sizes.md}`}
        aria-hidden="true"
      />
      {label && <span className="text-sm text-[#64748B]">{label}</span>}
    </div>
  );
}
