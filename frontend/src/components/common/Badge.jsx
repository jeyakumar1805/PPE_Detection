export default function Badge({ label, colorClasses }) {
  return (
    <span
      className={`inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium border border-transparent ${colorClasses.bg} ${colorClasses.text}`}
    >
      {label}
    </span>
  );
}
