import React, { useCallback, useState } from "react";
import { Activity, FileImage, FileText, RefreshCw, ShieldAlert } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import Alert from "../components/Alert";
import Button from "../components/Button";
import Card from "../components/Card";
import LoadingState from "../components/LoadingState";
import MetricCard from "../components/MetricCard";
import ScanTable from "../components/ScanTable";
import useAsyncData from "../hooks/useAsyncData";
import scanService from "../services/scanService";
import { downloadBlob } from "../utils/formatters";

export default function Dashboard() {
  const fetchSummary = useCallback(() => scanService.getAnalyticsSummary(), []);
  const { data, error, loading, refresh } = useAsyncData(fetchSummary);
  const [downloadingId, setDownloadingId] = useState("");

  async function downloadReport(scanId) {
    setDownloadingId(scanId);
    try {
      const blob = await scanService.downloadReport(scanId);
      downloadBlob(blob, `truelens-report-${scanId}.pdf`);
    } finally {
      setDownloadingId("");
    }
  }

  if (loading) {
    return <LoadingState label="Loading analytics..." />;
  }

  const summary = data || {
    authentic_image_count: 0,
    fake_news_count: 0,
    image_scans: 0,
    manipulated_image_count: 0,
    news_scans: 0,
    real_news_count: 0,
    recent_scans: [],
    total_scans: 0,
  };
  const chartData = [
    {
      flagged: summary.fake_news_count,
      name: "News",
      verified: summary.real_news_count,
    },
    {
      flagged: summary.manipulated_image_count,
      name: "Images",
      verified: summary.authentic_image_count,
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-950">Dashboard</h1>
          <p className="mt-1 text-sm text-gray-600">
            Your saved verification activity and model outcomes.
          </p>
        </div>
        <Button icon={RefreshCw} onClick={refresh} variant="secondary">
          Refresh
        </Button>
      </div>

      {error && <Alert>{error}</Alert>}

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard icon={Activity} label="Total scans" value={summary.total_scans} />
        <MetricCard
          icon={FileText}
          label="News scans"
          tone="violet"
          value={summary.news_scans}
        />
        <MetricCard
          icon={FileImage}
          label="Image scans"
          tone="emerald"
          value={summary.image_scans}
        />
        <MetricCard
          icon={ShieldAlert}
          label="Flagged results"
          tone="rose"
          value={summary.fake_news_count + summary.manipulated_image_count}
        />
      </div>

      <div className="grid gap-4 xl:grid-cols-[minmax(0,1fr)_minmax(0,1.4fr)]">
        <Card className="p-4">
          <h2 className="text-sm font-bold text-gray-900">Outcome distribution</h2>
          <div className="mt-4 h-64">
            <ResponsiveContainer height="100%" width="100%">
              <BarChart data={chartData}>
                <CartesianGrid stroke="#e5e7eb" strokeDasharray="3 3" />
                <XAxis dataKey="name" tick={{ fill: "#6b7280", fontSize: 12 }} />
                <YAxis allowDecimals={false} tick={{ fill: "#6b7280", fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="verified" fill="#0f766e" name="Verified" />
                <Bar dataKey="flagged" fill="#be123c" name="Flagged" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card>
          <div className="border-b border-gray-200 px-4 py-3">
            <h2 className="text-sm font-bold text-gray-900">Recent scans</h2>
          </div>
          <ScanTable
            downloadingId={downloadingId}
            onDownload={downloadReport}
            scans={summary.recent_scans}
          />
        </Card>
      </div>
    </div>
  );
}
