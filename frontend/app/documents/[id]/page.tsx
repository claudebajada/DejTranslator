"use client";
import { useEffect, useState, use } from "react";
import { fetchSegments, updateTranslation, approveSegment } from "@/lib/api";
import Link from "next/link";

export default function DocumentPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const [segments, setSegments] = useState<any[]>([]);

  useEffect(() => {
    loadSegments();
    const interval = setInterval(loadSegments, 5000);
    return () => clearInterval(interval);
  }, [id]);

  async function loadSegments() {
    const data = await fetchSegments(id);
    setSegments(data);
  }

  async function handleSave(segmentId: string, text: string) {
    await updateTranslation(segmentId, text);
    // Optimistic update
    setSegments(prev => prev.map(s => s.id === segmentId ? { ...s, final_en_text: text } : s));
  }

  async function handleApprove(segmentId: string) {
    await approveSegment(segmentId);
    setSegments(prev => prev.map(s => s.id === segmentId ? { ...s, status: "approved" } : s));
  }

  return (
    <div className="h-screen flex flex-col">
      <header className="p-4 border-b bg-white flex items-center justify-between">
        <Link href="/" className="text-blue-600 hover:underline">← Back</Link>
        <h1 className="font-bold">Review Document</h1>
      </header>

      <div className="flex-1 overflow-auto bg-gray-100 p-4">
        <div className="max-w-7xl mx-auto space-y-4">
          {segments.map((segment) => (
            <SegmentRow
              key={segment.id}
              segment={segment}
              onSave={handleSave}
              onApprove={handleApprove}
            />
          ))}
          {segments.length === 0 && <p className="text-center text-gray-500 mt-10">No segments yet. Processing...</p>}
        </div>
      </div>
    </div>
  );
}

function SegmentRow({ segment, onSave, onApprove }: { segment: any, onSave: any, onApprove: any }) {
  const [draft, setDraft] = useState(segment.final_en_text || segment.draft_en_text || "");
  const [isDirty, setIsDirty] = useState(false);

  // Sync draft if external update happens (e.g. from polling) and not dirty
  useEffect(() => {
    if (!isDirty) {
      setDraft(segment.final_en_text || segment.draft_en_text || "");
    }
  }, [segment, isDirty]);

  const handleChange = (e: any) => {
    setDraft(e.target.value);
    setIsDirty(true);
  };

  const handleSaveClick = () => {
    onSave(segment.id, draft);
    setIsDirty(false);
  };

  return (
    <div className={`grid grid-cols-3 gap-4 bg-white p-4 rounded shadow ${segment.status === 'approved' ? 'border-l-4 border-green-500' : ''}`}>
      {/* Source */}
      <div className="text-sm">
        <div className="font-semibold text-gray-500 mb-1">Source (FR)</div>
        <p>{segment.source_fr_text}</p>
        <div className="mt-2 text-xs text-gray-400">OCR Conf: {segment.ocr_confidence_avg}%</div>
      </div>

      {/* Editor */}
      <div className="flex flex-col">
        <div className="font-semibold text-gray-500 mb-1">Translation (EN)</div>
        <textarea
          className="flex-1 border rounded p-2 text-sm font-sans"
          rows={4}
          value={draft}
          onChange={handleChange}
        />
        <div className="mt-2 flex gap-2">
          {isDirty && (
            <button
              onClick={handleSaveClick}
              className="px-3 py-1 bg-blue-600 text-white rounded text-sm hover:bg-blue-700"
            >
              Save
            </button>
          )}
          {segment.status !== 'approved' && (
            <button
              onClick={() => onApprove(segment.id)}
              className="px-3 py-1 bg-green-600 text-white rounded text-sm hover:bg-green-700 ml-auto"
            >
              Approve
            </button>
          )}
        </div>
      </div>

      {/* Review */}
      <div className="text-sm">
        <div className="font-semibold text-gray-500 mb-1">Review (Gemini)</div>
        {segment.review_risk && (
            <div className={`inline-block px-2 py-0.5 rounded text-xs font-bold mb-2 ${
                segment.review_risk === 'high' ? 'bg-red-100 text-red-800' :
                segment.review_risk === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                'bg-green-100 text-green-800'
            }`}>
                Risk: {segment.review_risk.toUpperCase()}
            </div>
        )}

        {segment.review_issues && segment.review_issues.length > 0 ? (
            <ul className="space-y-2">
                {segment.review_issues.map((issue: any, i: number) => (
                    <li key={i} className="bg-red-50 p-2 rounded border border-red-100 text-xs">
                        <strong className="block text-red-700">{issue.type} ({issue.severity})</strong>
                        <p className="mt-1">{issue.problem}</p>
                        <p className="mt-1 text-gray-600 italic">Suggestion: {issue.suggested_fix}</p>
                    </li>
                ))}
            </ul>
        ) : (
            <p className="text-gray-400 italic">No issues detected.</p>
        )}
      </div>
    </div>
  );
}
