export default function Textarea({
  label,
  error,
  helperText,
  id,
  charCount,
  maxChar = 3000,
  minChar = 10,
  className = '',
  required = false,
  ...props
}) {
  const inputId = id || props.name;

  return (
    <div className="w-full space-y-1.5">
      <div className="flex justify-between items-center">
        {label && (
          <label htmlFor={inputId} className="block text-sm font-semibold text-slate-700">
            {label} {required && <span className="text-rose-500">*</span>}
          </label>
        )}
        {charCount !== undefined && (
          <span className={`text-xs font-mono font-medium ${
            charCount > maxChar ? 'text-rose-600 font-bold' : charCount < minChar ? 'text-slate-400' : 'text-slate-500'
          }`}>
            {charCount}/{maxChar}
          </span>
        )}
      </div>

      <textarea
        id={inputId}
        className={`w-full px-4 py-3 rounded-xl border bg-white text-slate-900 placeholder:text-slate-400 text-sm transition-all duration-200 outline-none resize-y min-h-[140px]
          ${error 
            ? 'border-rose-300 focus:border-rose-500 focus:ring-4 focus:ring-rose-500/10' 
            : 'border-slate-200 focus:border-brand-500 focus:ring-4 focus:ring-brand-500/10 hover:border-slate-300'
          } ${className}`}
        {...props}
      />

      {error ? (
        <p className="text-xs text-rose-600 font-medium flex items-center gap-1">
          <svg className="w-3.5 h-3.5" viewBox="0 0 20 20" fill="currentColor">
            <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
          </svg>
          {error}
        </p>
      ) : helperText ? (
        <p className="text-xs text-slate-500">{helperText}</p>
      ) : null}
    </div>
  );
}
