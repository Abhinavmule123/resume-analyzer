import { useCallback, useState } from "react";

export default function UploadZone({ onFile, disabled, loading }) {
  const [drag, setDrag] = useState(false);
  const [preview, setPreview] = useState(null);

  const handleFile = useCallback(
    (file) => {
      if (!file) return;
      const ok =
        file.type === "application/pdf" ||
        file.type ===
          "application/vnd.openxmlformats-officedocument.wordprocessingml.document" ||
        /\.pdf$/i.test(file.name) ||
        /\.docx$/i.test(file.name);
      if (!ok) {
        alert("Please upload a PDF or DOCX file.");
        return;
      }
      setPreview({ name: file.name, size: file.size });
      onFile(file);
    },
    [onFile]
  );

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setDrag(true);
      }}
      onDragLeave={() => setDrag(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDrag(false);
        const f = e.dataTransfer.files?.[0];
        handleFile(f);
      }}
      className={`relative rounded-2xl border-2 border-dashed transition-all duration-200 p-8 sm:p-12 text-center ${
        drag
          ? "border-sky-400 bg-sky-500/10 scale-[1.01]"
          : "border-slate-600 bg-slate-900/50 hover:border-slate-500"
      } ${disabled ? "opacity-50 pointer-events-none" : ""}`}
    >
      <input
        type="file"
        accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        className="absolute inset-0 w-full h-full opacity-0 cursor-pointer disabled:cursor-not-allowed"
        disabled={disabled || loading}
        onChange={(e) => handleFile(e.target.files?.[0])}
      />
      <div className="pointer-events-none">
        <div className="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-gradient-to-br from-sky-500/30 to-indigo-600/30 mb-4">
          <svg
            className="w-7 h-7 text-sky-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
            />
          </svg>
        </div>
        <p className="text-lg font-medium text-white mb-1">
          {loading ? "Uploading & parsing…" : "Drop your resume here"}
        </p>
        <p className="text-slate-400 text-sm mb-4">
          PDF or DOCX · max 15MB · drag & drop or click to browse
        </p>
        {preview && (
          <div className="inline-block rounded-xl bg-slate-800/80 px-4 py-3 text-left max-w-md mx-auto border border-slate-700">
            <p className="text-sky-300 font-mono text-sm truncate">{preview.name}</p>
            <p className="text-slate-500 text-xs mt-1">
              {(preview.size / 1024).toFixed(1)} KB
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
