import { Loader2 } from 'lucide-react';

const VARIANTS = {
  primary: 'bg-[#2563EB] hover:bg-[#1D4ED8] text-white border-transparent',
  secondary: 'bg-[#0F172A] hover:bg-[#1E293B] text-white border-transparent',
  outline:
    'bg-white hover:bg-slate-50 text-[#1E293B] border-slate-300',
  danger: 'bg-[#DC2626] hover:bg-[#B91C1C] text-white border-transparent',
  ghost: 'bg-transparent hover:bg-slate-100 text-[#1E293B] border-transparent',
};

const SIZES = {
  sm: 'px-3 py-1.5 text-xs',
  md: 'px-4 py-2.5 text-sm',
  lg: 'px-6 py-3 text-base',
};

export default function Button({
  children,
  type = 'button',
  variant = 'primary',
  size = 'md',
  loading = false,
  disabled = false,
  className = '',
  ...props
}) {
  const isDisabled = disabled || loading;

  return (
    <button
      type={type}
      disabled={isDisabled}
      className={`inline-flex items-center justify-center gap-2 rounded-lg border font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#2563EB] focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50 ${VARIANTS[variant] || VARIANTS.primary} ${SIZES[size] || SIZES.md} ${className}`}
      {...props}
    >
      {loading && <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />}
      {children}
    </button>
  );
}
