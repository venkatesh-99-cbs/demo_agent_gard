import { useEffect, useState } from 'react';
import { useAuth } from '../hooks/useAuth';
import {
  Shield,
  GitBranch,
  Scan,
  AlertTriangle,
  TrendingUp,
  Clock,
  ExternalLink,
  RefreshCw,
  LogOut,
  Layers,
  Sparkles
} from 'lucide-react';
import { Link } from 'react-router-dom';

interface DashboardStats {
  trust_score: number;
  repositories_connected: number;
  total_scans: number;
  critical_issues: number;
  high_issues: number;
  medium_issues: number;
  low_issues: number;
  recent_scans: any[];
}

export default function Dashboard() {
  const { user, token, logout } = useAuth();
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);

  const fetchStats = async () => {
    try {
      const res = await fetch('/api/dashboard', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      if (res.ok) {
        const data = await res.json();
        setStats(data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  };

  useEffect(() => {
    fetchStats();
  }, [token]);

  const handleRefresh = () => {
    setIsRefreshing(true);
    fetchStats();
  };

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[#030014]">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-purple-500"></div>
      </div>
    );
  }

  // Calculated overall risk levels
  const getScoreColor = (score: number) => {
    if (score >= 85) return 'text-emerald-400 border-emerald-500/20 bg-emerald-500/5';
    if (score >= 60) return 'text-amber-400 border-amber-500/20 bg-amber-500/5';
    return 'text-rose-400 border-rose-500/20 bg-rose-500/5';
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
            <div className="hidden md:flex gap-6 text-sm">
              <Link to="/" className="text-white font-medium">Dashboard</Link>
              <Link to="/repositories" className="text-gray-400 hover:text-white transition-colors">Repositories</Link>
            </div>
          </div>

          <div className="flex items-center gap-4">
            <button
              onClick={handleRefresh}
              disabled={isRefreshing}
              className="p-2 rounded-lg bg-white/[0.02] border border-white/[0.05] hover:bg-white/[0.06] text-gray-400 hover:text-white transition-colors"
            >
              <RefreshCw className={`w-4 h-4 ${isRefreshing ? 'animate-spin' : ''}`} />
            </button>
            <div className="flex items-center gap-3 pl-4 border-l border-white/[0.08]">
              <img
                src={user?.avatar_url || "https://avatars.githubusercontent.com/u/9919?v=4"}
                alt="Avatar"
                className="w-8 h-8 rounded-full border border-purple-500/30"
              />
              <span className="text-sm font-medium text-gray-200 hidden sm:inline-block">{user?.username}</span>
              <button
                onClick={logout}
                className="p-1.5 rounded-lg text-gray-500 hover:text-rose-400 hover:bg-rose-500/10 transition-colors"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Container */}
      <main className="max-w-7xl mx-auto w-full px-6 py-8 flex-1 space-y-8">

        {/* Welcome Block */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-6 glass-panel relative overflow-hidden">
          <div className="absolute top-0 right-0 w-80 h-80 bg-purple-600/10 rounded-full blur-[100px] pointer-events-none"></div>
          <div className="space-y-2">
            <h2 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">Security & DevSecOps Control Center</h2>
            <p className="text-gray-400 max-w-2xl text-sm leading-relaxed">
              Maintain high platform trust across all branches. AgentShield AI validates container configs, credentials, dependencies, and code safety paths seamlessly.
            </p>
          </div>
          <Link
            to="/repositories"
            className="self-start md:self-center px-5 py-2.5 rounded-xl bg-purple-600 hover:bg-purple-500 text-white font-semibold transition-all shadow-md shadow-purple-500/10 flex items-center gap-2"
          >
            <Layers className="w-4 h-4" />
            Connect Repositories
          </Link>
        </div>

        {/* Global Overview Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          <div className={`glass-panel p-6 flex flex-col justify-between ${stats ? getScoreColor(stats.trust_score) : ''}`}>
            <div>
              <span className="text-xs font-semibold uppercase tracking-wider text-gray-500">Avg Trust Score</span>
              <div className="text-4xl font-extrabold mt-1">{stats?.trust_score ?? 100.0}%</div>
            </div>
            <div className="text-xs text-gray-400 mt-4 flex items-center gap-1.5">
              <TrendingUp className="w-3.5 h-3.5 text-emerald-400" />
              <span>Weighted platform score</span>
            </div>
          </div>

          <div className="glass-panel p-6 flex flex-col justify-between">
            <div>
              <span className="text-xs font-semibold uppercase tracking-wider text-gray-500">Connected Repos</span>
              <div className="text-4xl font-extrabold mt-1 text-white">{stats?.repositories_connected ?? 0}</div>
            </div>
            <div className="text-xs text-gray-400 mt-4 flex items-center gap-1.5">
              <GitBranch className="w-3.5 h-3.5 text-purple-400" />
              <span>Validated projects in dashboard</span>
            </div>
          </div>

          <div className="glass-panel p-6 flex flex-col justify-between">
            <div>
              <span className="text-xs font-semibold uppercase tracking-wider text-gray-500">Total Runs / Scans</span>
              <div className="text-4xl font-extrabold mt-1 text-white">{stats?.total_scans ?? 0}</div>
            </div>
            <div className="text-xs text-gray-400 mt-4 flex items-center gap-1.5">
              <Scan className="w-3.5 h-3.5 text-indigo-400" />
              <span>Full compliance pipeline cycles</span>
            </div>
          </div>

          <div className="glass-panel p-6 flex flex-col justify-between">
            <div>
              <span className="text-xs font-semibold uppercase tracking-wider text-gray-500">Security Health</span>
              <div className="grid grid-cols-2 gap-2 mt-1">
                <div>
                  <span className="text-xs text-rose-400 font-bold block">🚨 {stats?.critical_issues ?? 0} Critical</span>
                  <span className="text-xs text-orange-400 block">⚠️ {stats?.high_issues ?? 0} High</span>
                </div>
                <div>
                  <span className="text-xs text-amber-400 block">⚡ {stats?.medium_issues ?? 0} Medium</span>
                  <span className="text-xs text-blue-400 block">🔍 {stats?.low_issues ?? 0} Low</span>
                </div>
              </div>
            </div>
            <div className="text-xs text-gray-400 mt-4 flex items-center gap-1.5">
              <AlertTriangle className="w-3.5 h-3.5 text-orange-400" />
              <span>Active un-remediated items</span>
            </div>
          </div>
        </div>

        {/* Scan Actions & History */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">

          {/* Main Action Scan feed */}
          <div className="lg:col-span-2 space-y-6">
            <div className="flex justify-between items-center">
              <h3 className="text-lg font-bold text-white flex items-center gap-2">
                <Clock className="w-5 h-5 text-purple-400" />
                Recent Validation Pipeline Runs
              </h3>
              <Link to="/repositories" className="text-sm text-purple-400 hover:text-purple-300 transition-colors">View All Repositories →</Link>
            </div>

            {stats?.recent_scans && stats.recent_scans.length > 0 ? (
              <div className="space-y-4">
                {stats.recent_scans.map((scan) => (
                  <div key={scan.id} className="glass-panel glass-panel-hover p-5 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 border border-white/[0.04]">
                    <div className="space-y-1">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="font-bold text-white text-sm">Scan #{scan.id}</span>
                        <span className={`text-[10px] uppercase font-extrabold px-2 py-0.5 rounded border ${
                          scan.deployment_decision === 'Ready to Deploy'
                            ? 'bg-emerald-950/40 text-emerald-400 border-emerald-500/30'
                            : scan.deployment_decision === 'Block Deployment'
                            ? 'bg-rose-950/40 text-rose-400 border-rose-500/30'
                            : 'bg-amber-950/40 text-amber-400 border-amber-500/30'
                        }`}>
                          {scan.deployment_decision}
                        </span>
                        <span className="text-xs text-gray-500 font-mono">({scan.branch})</span>
                      </div>
                      <p className="text-xs text-gray-400 line-clamp-1 max-w-[450px]">
                        {scan.ai_summary || "Analyzing repository commits, vulnerability scores, and packages..."}
                      </p>
                      <span className="text-[10px] text-gray-500 block">
                        Ran at: {new Date(scan.scanned_at).toLocaleString()}
                      </span>
                    </div>

                    <div className="flex items-center gap-4 w-full sm:w-auto justify-between sm:justify-end border-t border-white/[0.05] sm:border-0 pt-3 sm:pt-0">
                      <div className="text-right">
                        <span className="text-[10px] text-gray-500 block">TRUST SCORE</span>
                        <span className={`text-lg font-extrabold ${
                          scan.overall_trust_score >= 85 ? 'text-emerald-400' : scan.overall_trust_score >= 60 ? 'text-amber-400' : 'text-rose-400'
                        }`}>{scan.overall_trust_score}/100</span>
                      </div>
                      <Link
                        to={`/scan/${scan.id}`}
                        className="px-4 py-2 rounded-lg bg-white/[0.02] border border-white/[0.08] text-xs font-semibold text-gray-300 hover:text-white hover:bg-white/[0.06] transition-all flex items-center gap-1.5"
                      >
                        Details
                        <ExternalLink className="w-3 h-3" />
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="glass-panel p-12 text-center text-gray-500 space-y-4">
                <Shield className="w-12 h-12 mx-auto text-purple-500/20" />
                <p>No repository scans have been conducted yet.</p>
                <Link to="/repositories" className="inline-block px-4 py-2 rounded-lg bg-purple-600 hover:bg-purple-500 text-white font-semibold text-xs transition-colors">
                  Go to Repositories
                </Link>
              </div>
            )}
          </div>

          {/* Side panel with security advice / tips */}
          <div className="space-y-6">
            <h3 className="text-lg font-bold text-white flex items-center gap-2">
              <Sparkles className="w-5 h-5 text-purple-400" />
              DevSecOps Intelligence
            </h3>

            <div className="glass-panel p-6 space-y-4 relative overflow-hidden border border-purple-500/10">
              <div className="absolute -top-10 -right-10 w-40 h-40 bg-purple-500/10 rounded-full blur-2xl pointer-events-none"></div>
              <h4 className="font-bold text-purple-300 text-sm">Security Tip: Gitleaks Integrations</h4>
              <p className="text-xs text-gray-400 leading-relaxed">
                By setting up pre-commit Git hooks on your local workstation, secrets scanning operates continuously in the development sandbox, preventing vulnerable keys from ever leaking.
              </p>
            </div>

            <div className="glass-panel p-6 space-y-4 border border-indigo-500/10">
              <h4 className="font-bold text-indigo-300 text-sm">How Trust Scores are Weighted</h4>
              <div className="space-y-3">
                <div className="flex justify-between items-center text-xs">
                  <span className="text-gray-400">Security Vulnerabilities</span>
                  <span className="font-bold text-purple-400">40%</span>
                </div>
                <div className="w-full bg-white/[0.02] h-1.5 rounded-full overflow-hidden">
                  <div className="bg-purple-500 h-full" style={{width: '40%'}}></div>
                </div>

                <div className="flex justify-between items-center text-xs">
                  <span className="text-gray-400">Hardcoded Secret Detection</span>
                  <span className="font-bold text-indigo-400">30%</span>
                </div>
                <div className="w-full bg-white/[0.02] h-1.5 rounded-full overflow-hidden">
                  <div className="bg-indigo-500 h-full" style={{width: '30%'}}></div>
                </div>

                <div className="flex justify-between items-center text-xs">
                  <span className="text-gray-400">Third-party Dependencies</span>
                  <span className="font-bold text-pink-400">20%</span>
                </div>
                <div className="w-full bg-white/[0.02] h-1.5 rounded-full overflow-hidden">
                  <div className="bg-pink-500 h-full" style={{width: '20%'}}></div>
                </div>

                <div className="flex justify-between items-center text-xs">
                  <span className="text-gray-400">Code Quality & AST Checks</span>
                  <span className="font-bold text-emerald-400">10%</span>
                </div>
                <div className="w-full bg-white/[0.02] h-1.5 rounded-full overflow-hidden">
                  <div className="bg-emerald-500 h-full" style={{width: '10%'}}></div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
