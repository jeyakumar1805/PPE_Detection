import { useState } from "react";
import { Download, FileText } from "lucide-react";
import PageWrapper from "../../components/layout/PageWrapper";
import Card from "../../components/common/Card";
import Button from "../../components/common/Button";
import { generateReport } from "../../services/reportService";
import { getExportUrl } from "../../services/reportService";

export default function Reports() {
  const [fromDate, setFromDate] = useState("");
  const [toDate, setToDate] = useState("");
  const [status, setStatus] = useState(null);

  async function handleGenerate() {
    setStatus("generating");
    try {
      await generateReport({ from_date: fromDate, to_date: toDate, format: "csv" });
      setStatus("done");
    } catch {
      setStatus("error");
    }
  }

  return (
    <PageWrapper>
      <h1 className="text-xl font-semibold text-gray-50 mb-6">Reports</h1>

      <Card className="max-w-xl">
        <h2 className="text-sm font-medium text-gray-200 mb-4 flex items-center gap-2">
          <FileText size={16} /> Generate a compliance report
        </h2>

        <div className="grid grid-cols-2 gap-3 mb-4">
          <div>
            <label className="text-xs text-gray-400 mb-1.5 block">From</label>
            <input
              type="date"
              value={fromDate}
              onChange={(e) => setFromDate(e.target.value)}
              className="w-full bg-surface-2 border border-surface-border rounded-lg px-3 py-2 text-sm text-gray-100 focus:outline-none focus:border-accent"
            />
          </div>
          <div>
            <label className="text-xs text-gray-400 mb-1.5 block">To</label>
            <input
              type="date"
              value={toDate}
              onChange={(e) => setToDate(e.target.value)}
              className="w-full bg-surface-2 border border-surface-border rounded-lg px-3 py-2 text-sm text-gray-100 focus:outline-none focus:border-accent"
            />
          </div>
        </div>

        <div className="flex gap-2">
          <Button onClick={handleGenerate} disabled={status === "generating"}>
            {status === "generating" ? "Generating..." : "Generate report"}
          </Button>
          <a href={getExportUrl(fromDate, toDate)} download>
            <Button variant="secondary" className="flex items-center gap-1.5">
              <Download size={15} /> Export CSV
            </Button>
          </a>
        </div>

        {status === "done" && <p className="text-xs text-success mt-3">Report generation started.</p>}
        {status === "error" && <p className="text-xs text-danger mt-3">Failed to generate report.</p>}
      </Card>
    </PageWrapper>
  );
}
