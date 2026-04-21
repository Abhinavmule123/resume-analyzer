import { useState, useCallback } from "react";
import UploadZone from "../components/UploadZone.jsx";
import ParsedCards from "../components/ParsedCards.jsx";
import MatchScore from "../components/MatchScore.jsx";
import JobDescriptionInput from "../components/JobDescriptionInput.jsx";
import MissingSkills from "../components/MissingSkills.jsx";
import KeywordDensityChart from "../components/KeywordDensityChart.jsx";
import {
  uploadResume,
  analyzeMatch,
  getReportDownloadUrl,
  formatApiError,
} from "../services/api.js";
import { SAMPLE_JOB_DESCRIPTION } from "../sampleData.js";

export default function Dashboard() {
  const [loading, setLoading] = useState(false);
  const [analyzeLoading, setAnalyzeLoading] = useState(false);
  const [error, setError] = useState(null);
  const [resumeId, setResumeId] = useState(null);
  const [parsed, setParsed] = useState(null);
  const [filename, setFilename] = useState("");
  const [jobText, setJobText] = useState("");
  const [analysis, setAnalysis] = useState(null);

  const onFile = useCallback(async (f) => {
    setError(null);
    setAnalysis(null);
    setLoading(true);
    try {
      const data = await uploadResume(f);
      setResumeId(data.resume_id);
      setParsed(data.parsed);
      setFilename(data.filename);
    } catch (e) {
      setError(formatApiError(e) || "Upload failed");
      setResumeId(null);
      setParsed(null);
    } finally {
      setLoading(false);
    }
  }, []);

  const runAnalyze = async () => {
    if (!resumeId || !jobText.trim() || jobText.trim().length < 10) {
      setError("Enter a job description (at least 10 characters).");
      return;
    }
    setAnalyzeLoading(true);
    setError(null);
    try {
      const data = await analyzeMatch(resumeId, jobText, true);
      setAnalysis(data.analysis);
      if (data.parsed_snapshot) setParsed(data.parsed_snapshot);
    } catch (e) {
      setError(formatApiError(e) || "Analysis failed");
    } finally {
      setAnalyzeLoading(false);
    }
  };

  return (
    <div className="space-y-10">
      {error && (
        <div
          className="rounded-xl border border-red-500/40 bg-red-950/30 px-4 py-3 text-red-300 text-sm"
          role="alert"
        >
          {error}
        </div>
      )}
      <section>
        <h2 className="text-2xl font-bold text-white mb-2">Upload resume</h2>
        <p className="text-slate-400 mb-6 max-w-2xl">
          We extract contact info, skills (with normalization), education, and experience
          using spaCy NER and a curated skill lexicon.
        </p>
        <UploadZone onFile={onFile} disabled={loading} loading={loading} />
      </section>

      {parsed && (
        <section>
          <div className="flex flex-wrap items-center justify-between gap-4 mb-6">
            <div>
              <h2 className="text-2xl font-bold text-white">Parsed dashboard</h2>
              <p className="text-slate-500 text-sm font-mono">{filename}</p>
            </div>
            {resumeId && (
              <a
                href={getReportDownloadUrl(resumeId)}
                className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-600 text-sm text-slate-200 transition-colors"
              >
                Download PDF report
              </a>
            )}
          </div>
          <ParsedCards
            parsed={parsed}
            matchedSkills={analysis?.matched_skills}
          />
        </section>
      )}

      {resumeId && (
        <section className="space-y-6">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div>
              <h2 className="text-2xl font-bold text-white">Match to job</h2>
              <p className="text-slate-400 mt-1">
                Paste a job description to compute match score, gaps, and keyword density.
              </p>
            </div>
            <button
              type="button"
              onClick={() => setJobText(SAMPLE_JOB_DESCRIPTION)}
              className="text-sm text-sky-400 hover:text-sky-300 underline-offset-2 hover:underline"
            >
              Load sample JD
            </button>
          </div>
          <JobDescriptionInput
            value={jobText}
            onChange={setJobText}
            disabled={analyzeLoading}
          />
          <button
            type="button"
            onClick={runAnalyze}
            disabled={analyzeLoading}
            className="w-full sm:w-auto px-8 py-3 rounded-xl font-semibold bg-gradient-to-r from-sky-600 to-indigo-600 hover:from-sky-500 hover:to-indigo-500 text-white shadow-lg shadow-sky-900/40 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
          >
            {analyzeLoading ? "Analyzing…" : "Run job match analysis"}
          </button>
          <p className="text-xs text-slate-500">
            If analysis fails, check the red message at the top — ensure the API is running and
            MongoDB is up for uploads.
          </p>
        </section>
      )}

      {analysis && (
        <section className="space-y-8">
          <h2 className="text-2xl font-bold text-white">Match results</h2>
          {analysis.job_analyzed && (
            <div className="rounded-2xl border border-slate-700 bg-slate-900/50 p-5">
              <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">
                Job description used for this run ({analysis.job_analyzed.char_count} characters)
              </p>
              <p className="text-slate-300 text-sm leading-relaxed whitespace-pre-wrap font-mono">
                {analysis.job_analyzed.preview}
              </p>
            </div>
          )}
          <MatchScore
            score={analysis.match_score}
            components={analysis.components}
          />
          <MissingSkills
            missing={analysis.missing_skills}
            recommendations={analysis.recommendations}
            jdTermsMissing={analysis.jd_terms_missing_from_resume}
          />
          <div className="grid lg:grid-cols-2 gap-6">
            <KeywordDensityChart
              title="Resume keyword density"
              data={analysis.resume_keyword_density}
              accent="#34d399"
            />
            <KeywordDensityChart
              title="Job description keyword density"
              data={analysis.job_keyword_density}
              accent="#38bdf8"
            />
          </div>
          {resumeId && (
            <div className="flex justify-center">
              <a
                href={getReportDownloadUrl(resumeId)}
                className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-600 text-slate-200"
              >
                Download updated PDF report
              </a>
            </div>
          )}
        </section>
      )}
    </div>
  );
}
