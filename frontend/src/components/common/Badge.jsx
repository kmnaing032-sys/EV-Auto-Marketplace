const BADGE_VARIANTS = {
  neutral: 'bg-slate-100 text-slate-700',
  primary: 'bg-blue-50 text-[#2563EB]',
  cyan: 'bg-cyan-50 text-cyan-700',
  success: 'bg-green-50 text-[#16A34A]',
  warning: 'bg-amber-50 text-[#D97706]',
  danger: 'bg-red-50 text-[#DC2626]',
};

export default function Badge({
  children,
  variant = 'neutral',
  className = '',
}) {
  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${BADGE_VARIANTS[variant] || BADGE_VARIANTS.neutral} ${className}`}
    >
      {children}
    </span>
  );
}
