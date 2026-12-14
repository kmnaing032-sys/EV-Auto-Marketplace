import { forwardRef } from 'react';

const Select = forwardRef(function Select(
  { label, id, error, options = [], placeholder, className = '', ...props },
  ref
) {
  const selectId = id || props.name;

  return (
    <div className="w-full">
      {label && (
        <label
          htmlFor={selectId}
          className="mb-1.5 block text-sm font-medium text-[#1E293B]"
        >
          {label}
        </label>
      )}
      <select
        ref={ref}
        id={selectId}
        className={`w-full rounded-lg border bg-white px-3.5 py-2.5 text-sm text-[#1E293B] transition-colors focus:outline-none focus:ring-2 focus:ring-[#2563EB] focus:border-transparent disabled:cursor-not-allowed disabled:bg-slate-50 ${error ? 'border-[#DC2626] focus:ring-[#DC2626]' : 'border-slate-300'} ${className}`}
        aria-invalid={Boolean(error)}
        {...props}
      >
        {placeholder && <option value="">{placeholder}</option>}
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
      {error && (
        <p className="mt-1 text-xs text-[#DC2626]" role="alert">
          {error}
        </p>
      )}
    </div>
  );
});

export default Select;
