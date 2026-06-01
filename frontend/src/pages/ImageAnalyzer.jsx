import React, { useEffect, useMemo, useState } from "react";
import { Eraser, ScanSearch, Upload } from "lucide-react";
import Alert from "../components/Alert";
import Button from "../components/Button";
import Card from "../components/Card";
import PageHeader from "../components/PageHeader";
import StatusBadge from "../components/StatusBadge";
import scanService from "../services/scanService";
import { formatPercent } from "../utils/formatters";

export default function ImageAnalyzer() {
  const [error, setError] = useState("");
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const previewUrl = useMemo(() => (file ? URL.createObjectURL(file) : ""), [file]);

  useEffect(() => {
    return () => {
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
      }
    };
  }, [previewUrl]);

  async function analyze(event) {
    event.preventDefault();
    if (!file) {
      return;
    }
    setLoading(true);
    setError("");
    try {
      setResult(await scanService.analyzeImage(file));
    } catch (requestError) {
      setError(
        requestError.response?.data?.detail ||
          "Image analysis failed. Confirm that a fine-tuned checkpoint is available.",
      );
    } finally {
      setLoading(false);
    }
  }

  function selectFile(event) {
    const selected = event.target.files?.[0];
    if (!selected) {
      return;
    }
    if (selected.size > 10 * 1024 * 1024) {
      setError("Images must be 10 MB or smaller.");
      return;
    }
    setError("");
    setFile(selected);
    setResult(null);
  }

  function reset() {
    setError("");
    setFile(null);
    setResult(null);
  }

  return (
    <div className="space-y-6">
      <PageHeader
        description="Upload an image for manipulation scoring and anomaly localization."
        title="Image analyzer"
      />
      {error && <Alert>{error}</Alert>}
      <Card className="p-4">
        <form className="space-y-4" onSubmit={analyze}>
          <label
            className="flex min-h-32 cursor-pointer flex-col items-center justify-center rounded-md border border-dashed border-gray-300 bg-gray-50 p-4 text-center hover:border-teal-600"
            htmlFor="image-file"
          >
            <Upload aria-hidden="true" className="text-teal-700" size={22} />
            <span className="mt-2 text-sm font-semibold text-gray-800">
              Choose an image
            </span>
            <span className="mt-1 text-xs text-gray-500">PNG or JPEG, up to 10 MB</span>
            <input
              accept="image/png,image/jpeg"
              className="sr-only"
              id="image-file"
              onChange={selectFile}
              type="file"
            />
          </label>
          {file && (
            <div className="rounded-md border border-gray-200 p-3">
              <p className="text-sm font-medium text-gray-800">{file.name}</p>
              <img
                alt="Selected upload preview"
                className="mt-3 max-h-80 w-full object-contain"
                src={previewUrl}
              />
            </div>
          )}
          <div className="flex justify-end gap-2">
            <Button icon={Eraser} onClick={reset} variant="secondary">
              Clear
            </Button>
            <Button disabled={!file || loading} icon={ScanSearch} type="submit">
              {loading ? "Analyzing..." : "Analyze image"}
            </Button>
          </div>
        </form>
      </Card>

      {result && <ImageResult result={result} />}
    </div>
  );
}

function ImageResult({ result }) {
  const prediction = result.prediction;

  return (
    <Card className="p-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase text-gray-500">Model verdict</p>
          <div className="mt-2">
            <StatusBadge label={prediction.label} />
          </div>
        </div>
        <p className="text-2xl font-bold text-gray-950">
          {formatPercent(prediction.confidence)}
        </p>
      </div>
      <div className="mt-4 grid gap-4 lg:grid-cols-[180px_1fr]">
        <HeatmapGrid values={prediction.heatmap_grid} />
        <div>
          <h2 className="text-sm font-bold text-gray-900">Anomaly regions</h2>
          <div className="mt-2 space-y-2">
            {prediction.anomaly_regions.length ? (
              prediction.anomaly_regions.map((region, index) => (
                <div
                  className="rounded-md border border-gray-200 bg-gray-50 p-3 text-sm text-gray-700"
                  key={`${region.x}-${region.y}-${index}`}
                >
                  Region {index + 1}: ({region.x}, {region.y}), {region.width} x{" "}
                  {region.height}, score {formatPercent(region.score)}
                </div>
              ))
            ) : (
              <p className="text-sm text-gray-500">No localized regions were returned.</p>
            )}
          </div>
        </div>
      </div>
    </Card>
  );
}

function HeatmapGrid({ values }) {
  const flatValues = values.flat();

  return (
    <div>
      <h2 className="text-sm font-bold text-gray-900">Heatmap</h2>
      <div
        className="mt-2 grid aspect-square w-full max-w-44 overflow-hidden rounded-md border border-gray-200"
        style={{ gridTemplateColumns: `repeat(${values.length}, minmax(0, 1fr))` }}
      >
        {flatValues.map((value, index) => (
          <span
            key={`${index}-${value}`}
            style={{ backgroundColor: `rgba(190, 18, 60, ${value})` }}
          />
        ))}
      </div>
    </div>
  );
}
