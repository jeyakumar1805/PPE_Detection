import { motion } from "framer-motion";
import Card from "./Card";

export default function StatCard({ icon: Icon, label, value, accent = "text-accent" }) {
  return (
    <Card className="flex items-center gap-4">
      <div className={`w-11 h-11 rounded-lg bg-surface-2 flex items-center justify-center ${accent}`}>
        <Icon size={20} />
      </div>
      <div>
        <motion.div
          key={value}
          initial={{ opacity: 0, y: 6 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
          className="text-2xl font-semibold text-gray-50"
        >
          {value}
        </motion.div>
        <div className="text-xs text-gray-400 mt-0.5">{label}</div>
      </div>
    </Card>
  );
}
