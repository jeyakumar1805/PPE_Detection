import { Link } from "react-router-dom";
import { ROUTES } from "../../utils/constants";

export default function NotFound() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center gap-3 text-center px-4">
      <h1 className="text-4xl font-semibold text-gray-100">404</h1>
      <p className="text-gray-400 text-sm">This page doesn't exist.</p>
      <Link to={ROUTES.DASHBOARD} className="text-accent text-sm hover:underline">
        Back to dashboard
      </Link>
    </div>
  );
}
