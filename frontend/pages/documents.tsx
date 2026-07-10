import { useEffect, useRef, useState } from "react";

type UploadState = "Ready" | "Uploading" | "Processing" | "Indexed" | "Failed";

export default function Documents() {
  const [file, setFile] = useState<File | null>(null);
  const [orgId, setOrgId] = useState("org-demo");
  const [docs, setDocs] = useState<any[]>([]);
  const [message, setMessage] = useState("");
  const [uploadState, setUploadState] = useState<UploadState>("Ready");
  const [progress, setProgress] = useState(0);
  const inputRef = useRef<HTMLInputElement | null>(null);

  const backendUrl =
    process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

  useEffect(() => {
    fetchDocs();
  }, [orgId]);

  async function fetchDocs() {
    try {
      const res = await fetch(`${backendUrl}/api/documents/${orgId}`);
      if (res.ok) {
        const data = await res.json();
        setDocs(Array.isArray(data) ? data : []);
        return Array.isArray(data) ? data : [];
      }
    } catch {
      setDocs([]);
    }

    return [];
  }

  function formatBytes(bytes: number) {
    if (bytes === 0) return "0 B";

    const k = 1024;
    const sizes = ["B", "KB", "MB", "GB", "TB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));

    return `${parseFloat((bytes / Math.pow(k, i)).toFixed(2))} ${sizes[i]}`;
  }

  function upload() {
    if (!file) {
      setMessage("Please select a PDF before uploading.");
      return;
    }

    setMessage("");
    setUploadState("Uploading");
    setProgress(0);

    const fd = new FormData();
    fd.append("file", file);
    fd.append("organization_id", orgId);

    const xhr = new XMLHttpRequest();
    xhr.open("POST", `${backendUrl}/api/documents/upload`);

    xhr.upload.onprogress = function (event) {
      if (event.lengthComputable) {
        const percent = Math.round((event.loaded / event.total) * 100);
        setProgress(percent);
      }
    };

    xhr.onload = async function () {
      if (xhr.status >= 200 && xhr.status < 300) {
        setUploadState("Processing");

        let response: any = null;
        try {
          response = JSON.parse(xhr.responseText);
        } catch {
          response = { document_id: null };
        }

        setMessage("Upload complete. Building organizational knowledge index...");
        setFile(null);

        if (inputRef.current) {
          inputRef.current.value = "";
        }

        const documentId = response?.document_id;
        const startTime = Date.now();
        const timeout = 30000;

        const poll = async () => {
          const list = await fetchDocs();

          if (!documentId || list.find((doc: any) => doc.id === documentId)) {
            setUploadState("Indexed");
            setMessage("Document indexed successfully.");
            return;
          }

          if (Date.now() - startTime > timeout) {
            setUploadState("Failed");
            setMessage(
              "Processing timed out. The document may still be processing on the server."
            );
            return;
          }

          setTimeout(poll, 2000);
        };

        poll();
      } else {
        setUploadState("Failed");
        setMessage(`Upload failed: ${xhr.statusText || "Server error"}`);
      }
    };

    xhr.onerror = function () {
      setUploadState("Failed");
      setMessage("Upload failed due to a network error.");
    };

    xhr.send(fd);
  }

  function handleDrop(event: React.DragEvent<HTMLDivElement>) {
    event.preventDefault();

    const droppedFile = event.dataTransfer.files[0];
    if (droppedFile) {
      setFile(droppedFile);
      setUploadState("Ready");
      setMessage("");
    }
  }

  return (
    <div className="mx-auto max-w-7xl px-6 py-8">
      <header className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Documents</h1>
          <p className="mt-1 text-sm text-slate-600">
            Upload organization files to build your AI-powered institutional
            knowledge base.
          </p>
        </div>
      </header>

      <section className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-[2fr_1fr]">
        <div className="rounded-2xl border bg-white p-6 shadow-sm">
          <div
            onDrop={handleDrop}
            onDragOver={(event) => event.preventDefault()}
            className="rounded-2xl border-2 border-dashed border-slate-200 bg-slate-50 px-6 py-10 text-center"
          >
            <h2 className="text-lg font-semibold text-slate-900">
              Upload organizational documents
            </h2>

            <p className="mx-auto mt-2 max-w-md text-sm text-slate-600">
              Add annual reports, strategic plans, budgets, proposals,
              evaluation reports, and other institutional documents.
            </p>

            <div className="mt-5">
              <input
                ref={inputRef}
                type="file"
                accept="application/pdf"
                onChange={(event) => {
                  setFile(event.target.files?.[0] ?? null);
                  setUploadState("Ready");
                  setMessage("");
                }}
                className="text-sm"
              />
            </div>

            <div className="mt-5 text-sm text-slate-600">
              {file ? (
                <div className="mx-auto max-w-md rounded-xl border bg-white p-4 text-left">
                  <div className="font-medium text-slate-900">{file.name}</div>
                  <div className="mt-1 text-xs text-slate-500">
                    {formatBytes(file.size)} · {file.type || "application/pdf"}
                  </div>
                </div>
              ) : (
                <span>No file selected</span>
              )}
            </div>
          </div>

          <div className="mt-6 grid gap-4 sm:grid-cols-[1fr_auto] sm:items-end">
            <div>
              <label className="block text-sm font-medium text-slate-700">
                Organization ID
              </label>
              <input
                value={orgId}
                onChange={(event) => setOrgId(event.target.value)}
                className="mt-2 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
              />
            </div>

            <button
              onClick={upload}
              disabled={
                uploadState === "Uploading" || uploadState === "Processing"
              }
              className={`rounded-xl px-5 py-2.5 text-sm font-medium ${
                uploadState === "Uploading" || uploadState === "Processing"
                  ? "bg-slate-200 text-slate-600"
                  : "bg-indigo-600 text-white hover:bg-indigo-700"
              }`}
            >
              {uploadState === "Uploading"
                ? `Uploading ${progress}%`
                : uploadState === "Processing"
                ? "Processing..."
                : "Upload PDF"}
            </button>
          </div>

          <div className="mt-5 rounded-xl bg-slate-50 p-4 text-sm">
            <div className="flex items-center justify-between">
              <span className="text-slate-600">Status</span>
              <span className="font-semibold text-slate-900">
                {uploadState}
              </span>
            </div>

            {uploadState === "Uploading" && (
              <div className="mt-3 h-2 overflow-hidden rounded-full bg-slate-200">
                <div
                  style={{ width: `${progress}%` }}
                  className="h-2 rounded-full bg-indigo-600"
                />
              </div>
            )}

            {message && <p className="mt-3 text-slate-700">{message}</p>}
          </div>
        </div>

        <aside className="rounded-2xl border bg-white p-6 shadow-sm">
          <h3 className="text-lg font-semibold text-slate-900">
            Knowledge Base Status
          </h3>

          <p className="mt-2 text-sm text-slate-600">
            Documents are parsed, chunked, embedded, and indexed so GrantOS AI
            can answer questions with source-grounded context.
          </p>

          <div className="mt-6">
            <h4 className="text-sm font-semibold text-slate-900">
              Uploaded Documents
            </h4>

            <div className="mt-3 space-y-3">
              {docs.length === 0 && (
                <div className="rounded-xl border border-dashed p-4 text-sm text-slate-500">
                  No documents uploaded for this organization yet.
                </div>
              )}

              {docs.map((doc: any) => (
                <div
                  key={doc.id}
                  className="rounded-xl border bg-slate-50 p-3 text-sm"
                >
                  <div className="font-medium text-slate-900">
                    {doc.filename}
                  </div>
                  <div className="mt-1 text-xs text-slate-500">
                    Document ID: {doc.id}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </aside>
      </section>
    </div>
  );
}