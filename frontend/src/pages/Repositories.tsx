import { useEffect, useState } from 'react';
import { useAuth } from '../hooks/useAuth';
import {
  Shield,
  GitBranch,
  Plus,
  Globe,
  Search,
  Play,
  CheckCircle,
  Loader2,
  AlertCircle
} from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';

interface Repository {
  id: number;
  name: string;
  full_name: string;
  clone_url: string;
  default_branch: string;
  language: string | null;
  last_scanned_at: string | null;
}

export default function Repositories() {
  const { token, user } = useAuth();
  const navigate = useNavigate();
  const [repos, setRepos] = useState<Repository[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [search, setSearch] = useState('');

  // Connect repo modal / input fields
  const [newRepoName, setNewRepoName] = useState('');
  const [newRepoFull, setNewRepoFull] = useState('');
  const [newRepoUrl, setNewRepoUrl] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [showModal, setShowModal] = useState(false);

  // Scanning state
  const [scanningRepoId, setScanningRepoId] = useState<number | null>(null);

  const fetchRepos = async () => {
    try {
      const res = await fetch('/api/repositories', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      if (res.ok) {
        const data = await res.json();
        setRepos(data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchRepos();
  }, [token]);

  const handleConnectRepo = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newRepoName || !newRepoFull || !newRepoUrl) return;

    setIsSubmitting(true);
    try {
      const res = await fetch('/api/repositories', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          name: newRepoName,
          full_name: newRepoFull,
          clone_url: newRepoUrl,
          default_branch: 'main'
        })
      });
      if (res.ok) {
        const data = await res.json();
        setRepos(prev => [data, ...prev]);
        setShowModal(false);
        setNewRepoName('');
        setNewRepoFull('');
        setNewRepoUrl('');
      }
    } catch (e) {
      console.error(e);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleManualScan = async (repoId: number) => {
    setScanningRepoId(repoId);
    try {
      const res = await fetch('/api/scan', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ repository_id: repoId })
      });
      if (res.ok) {
        const scanData = await res.json();

        // Let's poll scan status until it completes, then redirect
        const interval = setInterval(async () => {
          const scanRes = await fetch(`/api/scan/${scanData.id}`, {
            headers: {
              'Authorization': `Bearer ${token}`
            }
          });
          if (scanRes.ok) {
            const scanStatus = await scanRes.json();
            if (scanStatus.status === 'completed' || scanStatus.status === 'failed') {
              clearInterval(interval);
              setScanningRepoId(null);
              navigate(`/scan/${scanStatus.id}`);
            }
          }
        }, 1500);
      } else {
        setScanningRepoId(null);
      }
    } catch (e) {
      console.error(e);
      setScanningRepoId(null);
    }
  };

  const filteredRepos = repos.filter(r =>
    r.name.toLowerCase().includes(search.toLowerCase()) ||
    r.full_name.toLowerCase().includes(search.toLowerCase())
  );

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[#030014]">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-purple-500"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex flex-col">
      {/* Navigation */}
      <nav className="glass-panel rounded-none border-t-0 border-x-0 border-b border-white/[0.05] sticky top-0 z-50 px-6 py-4">
        <div className="max-w-7xl mx-auto flex justify-between items-center">
          <div className="flex items-center gap-8">
            <Link to="/" className="flex items-center gap-2">
              <Shield className="w-6 h-6 text-purple-400" />
              <span className="font-bold text-lg tracking-wider text-white">AgentShield <span className="text-purple-400">AI</span></span>
            </Link>
            <div className="flex gap-6 text-sm">
              <Link to="/" className="text-gray-400 hover:text-white transition-colors">Dashboard</Link>
              <Link to="/repositories" className="text-white font-medium">Repositories</Link>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <img
              src={user?.avatar_url || "https://avatars.githubusercontent.com/u/9919?v=4"}
              alt="Avatar"
              className="w-8 h-8 rounded-full border border-purple-500/30"
            />
            <span className="text-sm font-medium text-gray-200 hidden sm:inline-block">{user?.username}</span>
          </div>
        </div>
      </nav>

      {/* Main Container */}
      <main className="max-w-7xl mx-auto w-full px-6 py-8 flex-1 space-y-6">

        {/* Repo Title Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold text-white flex items-center gap-2">
              <GitBranch className="w-6 h-6 text-purple-400" />
              Connected Repositories
            </h2>
            <p className="text-xs text-gray-400 mt-1">
              Select or register a repository to run instant security validation pipeline diagnostics.
            </p>
          </div>

          <button
            onClick={() => setShowModal(true)}
            className="px-4 py-2.5 rounded-xl bg-purple-600 hover:bg-purple-500 text-white font-semibold transition-all shadow-md shadow-purple-500/10 flex items-center gap-2 text-sm"
          >
            <Plus className="w-4 h-4" />
            Connect Repository
          </button>
        </div>

        {/* Search Bar */}
        <div className="relative max-w-md w-full">
          <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500" />
          <input
            type="text"
            placeholder="Search connected repositories..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full bg-white/[0.02] border border-white/[0.06] rounded-xl pl-10 pr-4 py-2.5 text-sm text-gray-300 focus:outline-none focus:border-purple-500/50 transition-colors"
          />
        </div>

        {/* Repos Grid */}
        {filteredRepos.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredRepos.map((repo) => (
              <div key={repo.id} className="glass-panel p-6 flex flex-col justify-between gap-6 border border-white/[0.03]">
                <div className="space-y-3">
                  <div className="flex justify-between items-start">
                    <div>
                      <h4 className="font-bold text-white text-lg tracking-tight line-clamp-1">{repo.name}</h4>
                      <span className="text-xs text-gray-500 font-mono">{repo.full_name}</span>
                    </div>
                    {repo.language && (
                      <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded bg-indigo-950/50 border border-indigo-500/30 text-indigo-300">
                        {repo.language}
                      </span>
                    )}
                  </div>

                  <div className="flex items-center gap-2 text-xs text-gray-400">
                    <Globe className="w-4 h-4 text-gray-500" />
                    <span className="truncate">{repo.clone_url}</span>
                  </div>

                  <div className="pt-2 border-t border-white/[0.04] text-xs text-gray-500 flex justify-between items-center">
                    <span>Default branch: <strong className="text-gray-300">{repo.default_branch}</strong></span>
                    {repo.last_scanned_at ? (
                      <span className="flex items-center gap-1">
                        <CheckCircle className="w-3.5 h-3.5 text-emerald-400" />
                        Scanned
                      </span>
                    ) : (
                      <span className="flex items-center gap-1 text-amber-500">
                        <AlertCircle className="w-3.5 h-3.5 text-amber-500" />
                        Unscanned
                      </span>
                    )}
                  </div>
                </div>

                <div className="flex gap-3">
                  <button
                    onClick={() => handleManualScan(repo.id)}
                    disabled={scanningRepoId !== null}
                    className="flex-1 py-2.5 rounded-lg bg-purple-600 hover:bg-purple-500 disabled:bg-purple-950 text-white font-semibold transition-all shadow-md text-xs flex items-center justify-center gap-2"
                  >
                    {scanningRepoId === repo.id ? (
                      <>
                        <Loader2 className="w-3.5 h-3.5 animate-spin" />
                        Validating...
                      </>
                    ) : (
                      <>
                        <Play className="w-3.5 h-3.5 fill-current" />
                        Start Manual Scan
                      </>
                    )}
                  </button>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="glass-panel p-16 text-center text-gray-500 space-y-4">
            <GitBranch className="w-12 h-12 mx-auto text-purple-500/10" />
            <p className="text-sm">No repositories found matching your filter criteria.</p>
          </div>
        )}

        {/* Modal definition */}
        {showModal && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
            <div className="glass-panel max-w-md w-full p-6 border border-white/[0.08] bg-[#0c0d19] space-y-4">
              <div className="flex justify-between items-center border-b border-white/[0.05] pb-3">
                <h3 className="text-lg font-bold text-white">Connect New Project</h3>
                <button onClick={() => setShowModal(false)} className="text-gray-500 hover:text-white font-bold">×</button>
              </div>

              <form onSubmit={handleConnectRepo} className="space-y-4">
                <div className="space-y-1">
                  <label className="text-xs font-semibold text-gray-400">Project Name</label>
                  <input
                    type="text"
                    required
                    placeholder="e.g. vulnerable-python-api"
                    value={newRepoName}
                    onChange={(e) => setNewRepoName(e.target.value)}
                    className="w-full bg-white/[0.02] border border-white/[0.08] rounded-lg px-3 py-2 text-sm text-gray-200 focus:outline-none focus:border-purple-500"
                  />
                </div>

                <div className="space-y-1">
                  <label className="text-xs font-semibold text-gray-400">Full Repository Name (owner/repo)</label>
                  <input
                    type="text"
                    required
                    placeholder="e.g. ShieldDeveloper/vulnerable-python-api"
                    value={newRepoFull}
                    onChange={(e) => setNewRepoFull(e.target.value)}
                    className="w-full bg-white/[0.02] border border-white/[0.08] rounded-lg px-3 py-2 text-sm text-gray-200 focus:outline-none focus:border-purple-500"
                  />
                </div>

                <div className="space-y-1">
                  <label className="text-xs font-semibold text-gray-400">Clone URL (HTTPS)</label>
                  <input
                    type="text"
                    required
                    placeholder="e.g. https://github.com/ShieldDeveloper/vulnerable-python-api"
                    value={newRepoUrl}
                    onChange={(e) => setNewRepoUrl(e.target.value)}
                    className="w-full bg-white/[0.02] border border-white/[0.08] rounded-lg px-3 py-2 text-sm text-gray-200 focus:outline-none focus:border-purple-500"
                  />
                </div>

                <div className="flex gap-3 pt-2">
                  <button
                    type="button"
                    onClick={() => setShowModal(false)}
                    className="flex-1 py-2 rounded-lg bg-white/[0.02] border border-white/[0.08] text-sm text-gray-300 hover:text-white"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={isSubmitting}
                    className="flex-1 py-2 rounded-lg bg-purple-600 hover:bg-purple-500 disabled:bg-purple-900 text-sm font-semibold text-white"
                  >
                    {isSubmitting ? 'Connecting...' : 'Connect'}
                  </button>
                </div>
              </form>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
