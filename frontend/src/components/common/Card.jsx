export default function Card({ children, className = '', padding = 'p-6' }) {
  return (
    <div
      className={`rounded-xl border border-[#E2E8F0] bg-white shadow-sm ${padding} ${className}`}
    >
      {children}
    </div>
  );
}
