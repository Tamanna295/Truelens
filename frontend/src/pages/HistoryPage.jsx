import React, { useCallback, useState } from "react";
import { RefreshCw } from "lucide-react";
import Alert from "../components/Alert";
import Button from "../components/Button";
import Card from "../components/Card";
import LoadingState from "../components/LoadingState";
import PageHeader from "../components/PageHeader";
import ScanTable from "../components/ScanTable";
import useAsyncData from "../hooks/useAsyncData";
import scanService from "../services/scanService";
import { downloadBlob } from "../utils/formatters";

export default function HistoryPage() {
  const fetchHistory = useCallback(() => scanService.getHistory(100), []);
  const { data, error, loading, refresh } = useAsyncData(fetchHistory);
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

  return (
    <div className="space-y-6">
      <PageHeader
        actions={
          <Button icon={RefreshCw} onClick={refresh} variant="secondary">
            Refresh
          </Button>
        }
        description="Review scans and export saved detection reports."
        title="Scan history"
      />
      {error && <Alert>{error}</Alert>}
      <Card>
        {loading ? (
          <LoadingState label="Loading scan history..." />
        ) : (
          <ScanTable
            downloadingId={downloadingId}
            onDownload={downloadReport}
            scans={data || []}
          />
        )}
      </Card>
    </div>
  );
}
