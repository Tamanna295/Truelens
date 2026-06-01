import React, { useState } from "react";
import { Eraser, ScanText } from "lucide-react";
import Alert from "../components/Alert";
import Button from "../components/Button";
import Card from "../components/Card";
import PageHeader from "../components/PageHeader";
import StatusBadge from "../components/StatusBadge";
import scanService from "../services/scanService";
import { formatPercent } from "../utils/formatters";

export default function NewsAnalyzer() {
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [text, setText] = useState("");

  async function analyze(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      setResult(await scanService.analyzeNews(text));
    } catch (requestError) {
      setError(requestError.response?.data?.detail || "News analysis failed.");
    } finally {
      setLoading(false);
    }
  }

  function reset() {
    setError("");
    setResult(null);
    setText("");
  }

  return (
    <div className="space-y-6">
      <PageHeader
        description="Submit article text to the NLP model for credibility scoring."
        title="News analyzer"
      />
      {error && <Alert>{error}</Alert>}
      <Card className="p-4">
        <form className="space-y-3" onSubmit={analyze}>
          <label className="block text-sm font-medium text-gray-700" htmlFor="news-text">
            Article text
            <textarea
              className="mt-1 min-h-48 w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 outline-none transition-colors placeholder:text-gray-400 focus:border-teal-600 focus:ring-2 focus:ring-teal-100"
              id="news-text"
              maxLength={20000}
              minLength={20}
              onChange={(event) => setText(event.target.value)}
              placeholder="Paste the article or claim you want to assess."
              required
              value={text}
            />
          </label>
          <div className="flex flex-wrap justify-between gap-3">
            <span className="text-xs text-gray-500">{text.length} / 20,000 characters</span>
            <div className="flex gap-2">
              <Button icon={Eraser} onClick={reset} variant="secondary">
                Clear
              </Button>
              <Button disabled={loading || text.length < 20} icon={ScanText} type="submit">
                {loading ? "Analyzing..." : "Analyze text"}
              </Button>
            </div>
          </div>
        </form>
      </Card>

      {result && (
        <Card className="p-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <p className="text-xs font-semibold uppercase text-gray-500">Model verdict</p>
              <div className="mt-2">
                <StatusBadge label={result.prediction.label} />
              </div>
            </div>
            <p className="text-2xl font-bold text-gray-950">
              {formatPercent(result.prediction.confidence)}
            </p>
          </div>
          <div className="mt-4 grid gap-3 sm:grid-cols-2">
            <Probability label="Fake probability" value={result.prediction.fake_probability} />
            <Probability label="Real probability" value={result.prediction.real_probability} />
          </div>
          <div className="mt-4">
            <h2 className="text-sm font-bold text-gray-900">Suspicious tokens</h2>
            <div className="mt-2 flex flex-wrap gap-2">
              {result.prediction.suspicious_tokens.length ? (
                result.prediction.suspicious_tokens.map((token) => (
                  <span
                    className="rounded-full bg-amber-50 px-2 py-1 text-xs font-medium text-amber-900 ring-1 ring-inset ring-amber-200"
                    key={token.token}
                  >
                    {token.token} ({token.weight.toFixed(3)})
                  </span>
                ))
              ) : (
                <p className="text-sm text-gray-500">No weighted tokens were identified.</p>
              )}
            </div>
          </div>
        </Card>
      )}
    </div>
  );
}

function Probability({ label, value }) {
  return (
    <div className="rounded-md border border-gray-200 bg-gray-50 p-3">
      <p className="text-xs text-gray-500">{label}</p>
      <p className="mt-1 font-bold text-gray-950">{formatPercent(value)}</p>
    </div>
  );
}
