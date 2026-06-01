import React from "react";
import { Download } from "lucide-react";
import { formatDateTime, formatPercent } from "../utils/formatters";
import Button from "./Button";
import StatusBadge from "./StatusBadge";

export default function ScanTable({ downloadingId, onDownload, scans }) {
  if (!scans.length) {
    return (
      <p className="px-4 py-8 text-center text-sm text-gray-500">
        No scans recorded yet.
      </p>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="min-w-full divide-y divide-gray-200 text-left text-sm">
        <thead className="bg-gray-50 text-xs uppercase text-gray-500">
          <tr>
            <th className="px-4 py-3 font-semibold">Type</th>
            <th className="px-4 py-3 font-semibold">Result</th>
            <th className="px-4 py-3 font-semibold">Confidence</th>
            <th className="px-4 py-3 font-semibold">Created</th>
            <th className="px-4 py-3 text-right font-semibold">Report</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-100">
          {scans.map((scan) => (
            <tr className="text-gray-700" key={scan.id}>
              <td className="px-4 py-3 capitalize">{scan.analysis_type}</td>
              <td className="px-4 py-3">
                <StatusBadge label={scan.label} />
              </td>
              <td className="px-4 py-3">{formatPercent(scan.confidence)}</td>
              <td className="px-4 py-3">{formatDateTime(scan.created_at)}</td>
              <td className="px-4 py-3 text-right">
                <Button
                  aria-label={`Download report for ${scan.analysis_type} scan`}
                  disabled={downloadingId === scan.id}
                  icon={Download}
                  onClick={() => onDownload(scan.id)}
                  variant="ghost"
                >
                  PDF
                </Button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
