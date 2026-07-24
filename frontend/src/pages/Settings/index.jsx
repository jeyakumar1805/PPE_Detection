import { useEffect, useState } from "react";
import PageWrapper from "../../components/layout/PageWrapper";
import Card from "../../components/common/Card";
import Button from "../../components/common/Button";
import Loader from "../../components/common/Loader";
import apiClient from "../../services/apiClient";

export default function Settings() {
  const [settings, setSettings] = useState(null);
  const [isSaving, setIsSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    apiClient.get("/settings").then(({ data }) => setSettings(data));
  }, []);

  async function handleSave() {
    setIsSaving(true);
    setSaved(false);
    try {
      const { data } = await apiClient.put("/settings", settings);
      setSettings(data);
      setSaved(true);
    } finally {
      setIsSaving(false);
    }
  }

  if (!settings) return <PageWrapper><Loader label="Loading settings..." /></PageWrapper>;

  return (
    <PageWrapper>
      <h1 className="text-xl font-semibold text-gray-50 mb-6">Settings</h1>

      <Card className="max-w-lg">
        <h2 className="text-sm font-medium text-gray-200 mb-4">Compliance rules</h2>

        <label className="text-xs text-gray-400 mb-1.5 block">Violation confidence threshold</label>
        <input
          type="number"
          step="0.05"
          min="0"
          max="1"
          value={settings.violation_confidence_threshold}
          onChange={(e) =>
            setSettings({ ...settings, violation_confidence_threshold: parseFloat(e.target.value) })
          }
          className="w-full bg-surface-2 border border-surface-border rounded-lg px-3 py-2 text-sm text-gray-100 mb-4 focus:outline-none focus:border-accent"
        />

        <label className="text-xs text-gray-400 mb-1.5 block">Detection retention (days)</label>
        <input
          type="number"
          min="1"
          value={settings.detection_retention_days}
          onChange={(e) => setSettings({ ...settings, detection_retention_days: parseInt(e.target.value, 10) })}
          className="w-full bg-surface-2 border border-surface-border rounded-lg px-3 py-2 text-sm text-gray-100 mb-4 focus:outline-none focus:border-accent"
        />

        <label className="text-xs text-gray-400 mb-1.5 block">Required PPE (comma-separated)</label>
        <input
          type="text"
          value={settings.required_ppe.join(", ")}
          onChange={(e) =>
            setSettings({ ...settings, required_ppe: e.target.value.split(",").map((s) => s.trim()) })
          }
          className="w-full bg-surface-2 border border-surface-border rounded-lg px-3 py-2 text-sm text-gray-100 mb-4 focus:outline-none focus:border-accent"
        />

        <Button onClick={handleSave} disabled={isSaving}>
          {isSaving ? "Saving..." : "Save changes"}
        </Button>
        {saved && <p className="text-xs text-success mt-3">Settings saved.</p>}
      </Card>
    </PageWrapper>
  );
}
