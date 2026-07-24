export default function Loader({ label = "Loading..." }) {
  return (
    <div className="flex flex-col items-center justify-center gap-3 py-16 text-gray-400">
      <div className="w-8 h-8 border-2 border-surface-border border-t-accent rounded-full animate-spin" />
      <span className="text-sm">{label}</span>
    </div>
  );
}
