import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import {
  Shield,
  ChevronLeft,
  Terminal,
  AlertTriangle,
  Download,
  Sparkles,
  Layers,
  ShieldCheck
} from 'lucide-react';

interface ScanReport {
  id: number;
  repository_id: number;
  commit_sha: string;
  branch: string;
  status: string;
  security_score: number;
  secrets_score: number;
  dependency_score: number;
  code_quality_score: number;
  overall_trust_score: number;
  deployment_decision: string;
  ai_summary: string | null;
  top_risks: string | null;
  recommendations: string | null;
  scanned_at: string;
  findings: any[];
  repository: any;
}

export default function ScanResult() {
  const { id } = useParams();
  const { token, user } = useAuth();
  const [report, setReport] = useState<ScanReport | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [activeCategoryFilter, setActiveCategoryFilter] = useState<string | null>(null);

  useEffect(() => {
    const fetchReport = async () => {
      try {
        const res = await fetch(`/api/scan/${id}`, {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });
        if (res.ok) {
          const data = await res.json();
          setReport(data);
        }
      } catch (e) {
        console.error(e);
      } finally {
        setIsLoading(false);
      }
    };
    fetchReport();
  }, [id, token]);

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[#030014]">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-purple-500"></div>
      </div>
    );
  }

  if (!report) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center bg-[#030014] text-center space-y-4">
        <AlertTriangle className="w-16 h-16 text-rose-500" />
        <h3 className="text-xl font-bold text-white">Validation Pipeline Report Not Found</h3>
        <p className="text-gray-400 text-sm">Please return to the dashboard and ensure database has finished running scan.</p>
        <Link to="/" className="px-6 py-2.5 rounded-xl bg-purple-600 text-white font-semibold text-xs">Return Dashboard</Link>
      </div>
    );
  }

  // Filter findings based on categories
  const filteredFindings = activeCategoryFilter
    ? report.findings.filter(f => f.category === activeCategoryFilter)
    : report.findings;

  const getDecisionBadge = (decision: string) => {
    switch(decision) {
      case 'Ready to Deploy':
        return 'bg-emerald-950/40 text-emerald-400 border-emerald-500/30';
      case 'Block Deployment':
        return 'bg-rose-950/40 text-rose-400 border-rose-500/30';
      default:
        return 'bg-amber-950/40 text-amber-400 border-amber-500/30';
    }
  };

  const getSeverityBadge = (severity: string) => {
    switch(severity) {
      case 'Critical':
        return 'bg-rose-950/40 text-rose-400 border-rose-500/30';
      case 'High':
        return 'bg-orange-950/40 text-orange-400 border-orange-500/30';
      case 'Medium':
        return 'bg-amber-950/40 text-amber-400 border-amber-500/30';
      default:
        return 'bg-blue-950/40 text-blue-400 border-blue-500/30';
    }
  };

  return (
    <div className="min-h-screen flex flex-col">
      {/* Navbar Dashboard */}
      <nav className="glass-panel rounded-none border-t-0 border-x-0 border-b border-white/[0.05] sticky top-0 z-50 px-6 py-4">
        <div className="max-w-7xl mx-auto flex justify-between items-center">
          <div className="flex items-center gap-8">
            <Link to="/" className="flex items-center gap-2">
              <Shield className="w-6 h-6 text-purple-400" />
              <span className="font-bold text-lg tracking-wider text-white">AgentShield <span className="text-purple-400">AI</span></span>
            </Link>
            <div className="flex gap-6 text-sm">
              <Link to="/" className="text-gray-400 hover:text-white transition-colors">Dashboard</Link>
              <Link to="/repositories" className="text-gray-400 hover:text-white transition-colors">Repositories</Link>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <img
              src={user?.avatar_url || "https://avatars.githubusercontent.com/u/9919?v=4"}
              alt="Avatar"
              className="w-8 h-8 rounded-full border border-purple-500/30"
            />
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto w-full px-6 py-8 flex-1 space-y-8">

        {/* Navigation Breadcrumb */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <Link to="/" className="inline-flex items-center gap-2 text-sm text-gray-400 hover:text-white transition-colors">
            <ChevronLeft className="w-4 h-4" />
            Back to Dashboard
          </Link>

          <div className="flex gap-3">
            <a
              href={`/api/report/${report.id}`}
              target="_blank"
              rel="noreferrer"
              className="px-4 py-2 rounded-xl bg-[#111322] border border-white/[0.08] text-xs font-semibold text-gray-300 hover:text-white hover:bg-[#1a1d33] transition-all flex items-center gap-2"
            >
              <Download className="w-3.5 h-3.5" />
              Download HTML Report
            </a>
            <a
              href={`/api/report/pdf/${report.id}`}
              target="_blank"
              rel="noreferrer"
              className="px-4 py-2 rounded-xl bg-purple-600 hover:bg-purple-500 text-xs font-semibold text-white transition-all flex items-center gap-2"
            >
              <Download className="w-3.5 h-3.5" />
              Download PDF Report
            </a>
          </div>
        </div>

        {/* Scan Header metadata */}
        <div className="glass-panel p-6 border border-white/[0.03] space-y-6">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 pb-6 border-b border-white/[0.05]">
            <div className="space-y-1">
              <span className="text-xs text-purple-400 font-semibold uppercase tracking-widest font-mono">REPOSITORY VERIFIED</span>
              <h2 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">{report.repository.full_name}</h2>
              <div className="flex items-center gap-4 text-xs text-gray-400 pt-1 flex-wrap">
                <span className="font-mono bg-white/[0.02] px-2 py-0.5 rounded border border-white/[0.05]">Branch: {report.branch}</span>
                <span className="font-mono bg-white/[0.02] px-2 py-0.5 rounded border border-white/[0.05]">Commit: {report.commit_sha?.substring(0, 7) || 'N/A'}</span>
                <span>Language: <strong className="text-gray-300">{report.repository.language}</strong></span>
                <span>Scanned at: {new Date(report.scanned_at).toLocaleString()}</span>
              </div>
            </div>

            <div className="flex flex-row items-center gap-4 bg-white/[0.01] border border-white/[0.04] p-4 rounded-xl">
              <div className="text-left sm:text-right">
                <span className="text-[10px] text-gray-500 font-bold uppercase block tracking-wider">DEPLOYMENT DECISION</span>
                <span className={`text-sm font-extrabold uppercase px-3 py-1 rounded border inline-block mt-1 ${getDecisionBadge(report.deployment_decision)}`}>
                  {report.deployment_decision}
                </span>
              </div>
            </div>
          </div>

          {/* Scoring indicators */}
          <div className="grid grid-cols-2 md:grid-cols-5 gap-6 text-center">
            <div className="p-4 bg-white/[0.01] border border-white/[0.03] rounded-xl flex flex-col justify-between">
              <span className="text-[10px] text-gray-500 font-bold uppercase tracking-wider block">Security Code</span>
              <span className="text-2xl font-extrabold text-white mt-1">{report.security_score}%</span>
              <div className="w-full bg-white/[0.02] h-1.5 rounded-full overflow-hidden mt-2">
                <div className="bg-purple-500 h-full" style={{width: `${report.security_score}%`}}></div>
              </div>
            </div>

            <div className="p-4 bg-white/[0.01] border border-white/[0.03] rounded-xl flex flex-col justify-between">
              <span className="text-[10px] text-gray-500 font-bold uppercase tracking-wider block">Secrets Vault</span>
              <span className="text-2xl font-extrabold text-white mt-1">{report.secrets_score}%</span>
              <div className="w-full bg-white/[0.02] h-1.5 rounded-full overflow-hidden mt-2">
                <div className="bg-indigo-500 h-full" style={{width: `${report.secrets_score}%`}}></div>
              </div>
            </div>

            <div className="p-4 bg-white/[0.01] border border-white/[0.03] rounded-xl flex flex-col justify-between">
              <span className="text-[10px] text-gray-500 font-bold uppercase tracking-wider block">Dependencies</span>
              <span className="text-2xl font-extrabold text-white mt-1">{report.dependency_score}%</span>
              <div className="w-full bg-white/[0.02] h-1.5 rounded-full overflow-hidden mt-2">
                <div className="bg-pink-500 h-full" style={{width: `${report.dependency_score}%`}}></div>
              </div>
            </div>

            <div className="p-4 bg-white/[0.01] border border-white/[0.03] rounded-xl flex flex-col justify-between">
              <span className="text-[10px] text-gray-500 font-bold uppercase tracking-wider block">Code Quality</span>
              <span className="text-2xl font-extrabold text-white mt-1">{report.code_quality_score}%</span>
              <div className="w-full bg-white/[0.02] h-1.5 rounded-full overflow-hidden mt-2">
                <div className="bg-emerald-500 h-full" style={{width: `${report.code_quality_score}%`}}></div>
              </div>
            </div>

            <div className="col-span-2 md:col-span-1 p-4 bg-purple-950/10 border border-purple-500/20 rounded-xl flex flex-col justify-between">
              <span className="text-[10px] text-purple-400 font-bold uppercase tracking-wider block">Overall Trust</span>
              <span className="text-3xl font-extrabold text-purple-300 mt-1">{report.overall_trust_score}/100</span>
              <span className="text-[10px] text-gray-500 block mt-2">Global weighted mean</span>
            </div>
          </div>
        </div>

        {/* AI summary block */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">

          <div className="lg:col-span-2 space-y-6">
            <div className="glass-panel p-6 border border-white/[0.03] relative overflow-hidden space-y-4">
              <div className="absolute top-0 right-0 w-64 h-64 bg-purple-600/5 rounded-full blur-[80px] pointer-events-none"></div>
              <h3 className="text-lg font-bold text-white flex items-center gap-2">
                <Sparkles className="w-5 h-5 text-purple-400" />
                AI Compliance Summary
              </h3>
              <p className="text-gray-300 text-sm leading-relaxed">
                {report.ai_summary || "Our DevSecOps AI is generating and aligning the security compliance summaries..."}
              </p>
            </div>

            {/* Finding list Filter tags */}
            <div className="space-y-4">
              <div className="flex items-center justify-between flex-wrap gap-4">
                <h3 className="text-lg font-bold text-white flex items-center gap-2">
                  <Terminal className="w-5 h-5 text-indigo-400" />
                  Compliance Vulnerability findings ({filteredFindings.length})
                </h3>

                {/* Filters */}
                <div className="flex gap-2 text-xs">
                  <button
                    onClick={() => setActiveCategoryFilter(null)}
                    className={`px-3 py-1.5 rounded-lg border font-medium transition-all ${!activeCategoryFilter ? 'bg-purple-600 border-purple-500 text-white' : 'bg-white/[0.02] border-white/[0.05] text-gray-400'}`}
                  >
                    All Findings
                  </button>
                  <button
                    onClick={() => setActiveCategoryFilter('security')}
                    className={`px-3 py-1.5 rounded-lg border font-medium transition-all ${activeCategoryFilter === 'security' ? 'bg-purple-600 border-purple-500 text-white' : 'bg-white/[0.02] border-white/[0.05] text-gray-400'}`}
                  >
                    Security Code
                  </button>
                  <button
                    onClick={() => setActiveCategoryFilter('secret')}
                    className={`px-3 py-1.5 rounded-lg border font-medium transition-all ${activeCategoryFilter === 'secret' ? 'bg-purple-600 border-purple-500 text-white' : 'bg-white/[0.02] border-white/[0.05] text-gray-400'}`}
                  >
                    Secrets
                  </button>
                  <button
                    onClick={() => setActiveCategoryFilter('dependency')}
                    className={`px-3 py-1.5 rounded-lg border font-medium transition-all ${activeCategoryFilter === 'dependency' ? 'bg-purple-600 border-purple-500 text-white' : 'bg-white/[0.02] border-white/[0.05] text-gray-400'}`}
                  >
                    Dependencies
                  </button>
                </div>
              </div>

              {filteredFindings.length > 0 ? (
                <div className="space-y-4">
                  {filteredFindings.map((find, idx) => (
                    <div key={idx} className="glass-panel p-5 border border-white/[0.03] space-y-4">
                      <div className="flex items-start justify-between gap-4 flex-wrap">
                        <div className="space-y-1">
                          <div className="flex items-center gap-2 flex-wrap">
                            <span className={`text-[10px] font-bold uppercase px-2 py-0.5 rounded border ${getSeverityBadge(find.severity)}`}>
                              {find.severity}
                            </span>
                            <span className="text-xs text-gray-500 font-mono">Category: {find.category.toUpperCase()}</span>
                            {find.owasp_mapping && (
                              <span className="text-[10px] text-purple-300 font-semibold bg-purple-950/40 border border-purple-500/20 px-2 py-0.5 rounded">
                                OWASP: {find.owasp_mapping}
                              </span>
                            )}
                            {find.cve_id && (
                              <span className="text-[10px] text-pink-300 font-mono bg-pink-950/40 border border-pink-500/20 px-2 py-0.5 rounded">
                                {find.cve_id}
                              </span>
                            )}
                          </div>
                          <h4 className="font-bold text-white text-base pt-1">{find.title}</h4>
                        </div>

                        {find.file_path && (
                          <div className="text-right">
                            <span className="text-xs text-gray-500 font-mono block bg-white/[0.01] border border-white/[0.05] px-2.5 py-1 rounded">
                              {find.file_path}:{find.line_number || 1}
                            </span>
                          </div>
                        )}
                      </div>

                      <div className="p-3 bg-white/[0.01] border-l-2 border-purple-500/30 text-xs text-gray-300 leading-relaxed">
                        <span className="font-semibold text-gray-200 block mb-1">Finding Description:</span>
                        {find.description}
                      </div>

                      {find.recommendation && (
                        <div className="p-3 bg-emerald-950/10 border-l-2 border-emerald-500/30 text-xs text-emerald-300 leading-relaxed">
                          <span className="font-semibold text-emerald-200 block mb-1">Remediation Action:</span>
                          {find.recommendation}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              ) : (
                <div className="glass-panel p-12 text-center text-gray-500">
                  No issues found for the active filter. Highly secure!
                </div>
              )}
            </div>
          </div>

          {/* AI Advisor side block */}
          <div className="space-y-6">
            <h3 className="text-lg font-bold text-white flex items-center gap-2">
              <Layers className="w-5 h-5 text-purple-400" />
              Impact Summary
            </h3>

            {/* Top Risks */}
            <div className="glass-panel p-6 border border-rose-500/10 space-y-3">
              <div className="flex items-center gap-2 text-rose-400 font-bold text-sm">
                <AlertTriangle className="w-4.5 h-4.5" />
                Top Identified Risks
              </div>
              <p className="text-xs text-gray-400 leading-relaxed white-space-pre-line">
                {report.top_risks || "No outstanding critical vulnerabilities identified."}
              </p>
            </div>

            {/* Recommendations */}
            <div className="glass-panel p-6 border border-emerald-500/10 space-y-3">
              <div className="flex items-center gap-2 text-emerald-400 font-bold text-sm">
                <ShieldCheck className="w-4.5 h-4.5" />
                Remediation Checklist
              </div>
              <p className="text-xs text-gray-400 leading-relaxed white-space-pre-line">
                {report.recommendations || "Perform baseline security inspections regularly."}
              </p>
            </div>
          </div>

        </div>

      </main>
    </div>
  );
}
