export default function Button({ children, variant = "primary", className = "", ...props }) {
  const base = "px-4 py-2 rounded-lg text-sm font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed";
  const variants = {
    primary: "bg-accent hover:bg-accent-hover text-white",
    secondary: "bg-surface-2 hover:bg-surface-border text-gray-100 border border-surface-border",
    danger: "bg-danger/15 hover:bg-danger/25 text-danger border border-danger/30",
  };
  return (
    <button className={`${base} ${variants[variant]} ${className}`} {...props}>
      {children}
    </button>
  );
}
