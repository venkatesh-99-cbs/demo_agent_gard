import { useAuth } from '../hooks/useAuth';
import { Shield, Github, Sparkles, Terminal, ChevronRight } from 'lucide-react';

export default function Login() {
  const { loginWithGithub } = useAuth();

  const handleGithubClick = () => {
    // For direct offline sandbox/hackathon click-to-play, we immediately exchange a mock code
    loginWithGithub("mock-hackathon-demo-code");
  };

  return (
    <div className="relative min-h-screen flex flex-col justify-between overflow-hidden">
      {/* Background Cyber Glow Grid */}
      <div className="absolute inset-0 z-0 pointer-events-none opacity-20 bg-[linear-gradient(to_right,#1f2937_1px,transparent_1px),linear-gradient(to_bottom,#1f2937_1px,transparent_1px)] bg-[size:4rem_4rem]"></div>

      {/* Header navbar */}
      <header className="relative z-10 max-w-7xl mx-auto w-full px-6 py-6 flex justify-between items-center">
        <div className="flex items-center gap-2">
          <div className="p-2 rounded-lg bg-purple-600/20 border border-purple-500/30">
            <Shield className="w-6 h-6 text-purple-400" />
          </div>
          <span className="font-bold text-xl tracking-wider text-white">AgentShield <span className="text-purple-400">AI</span></span>
        </div>
        <div className="flex items-center gap-4 text-sm text-gray-400">
          <span>v1.0 MVP</span>
          <a href="https://github.com" target="_blank" rel="noreferrer" className="hover:text-white transition-colors">
            <Github className="w-5 h-5" />
          </a>
        </div>
      </header>

      {/* Hero Body */}
      <main className="relative z-10 max-w-7xl mx-auto w-full px-6 flex-1 flex flex-col lg:flex-row items-center justify-center gap-12 lg:gap-24 my-12">
        <div className="flex-1 text-center lg:text-left space-y-6 max-w-xl">
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-purple-950/40 border border-purple-500/30 text-xs text-purple-300 font-medium">
            <Sparkles className="w-3.5 h-3.5 text-purple-400" />
            Repository Trust Platform
          </div>

          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight leading-none text-white">
            Build Faster.<br />
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-purple-400 via-violet-400 to-indigo-400">Validate Smarter.</span><br />
            Deploy Safer.
          </h1>

          <p className="text-gray-400 text-lg leading-relaxed">
            AgentShield AI continuously scans your GitHub repositories after every push.
            Instantly detect security vulnerabilities, hardcoded secrets, dangerous dependencies,
            and map them directly to OWASP Top 10 with detailed AI summary reports.
          </p>

          <div className="flex flex-col sm:flex-row items-center justify-center lg:justify-start gap-4 pt-4">
            <button
              onClick={handleGithubClick}
              className="w-full sm:w-auto px-8 py-4 rounded-xl font-bold bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white shadow-lg shadow-purple-500/20 transition-all flex items-center justify-center gap-3 border border-purple-400/20 group"
            >
              <Github className="w-5 h-5" />
              Sign in with GitHub
              <ChevronRight className="w-4 h-4 transition-transform group-hover:translate-x-1" />
            </button>
            <span className="text-xs text-gray-500 max-w-[200px] text-center sm:text-left">
              * Click to log in using our automated sandbox profile.
            </span>
          </div>

          {/* Quick Stats Grid */}
          <div className="grid grid-cols-3 gap-4 pt-8 border-t border-white/[0.05]">
            <div>
              <div className="text-2xl font-bold text-white">40%</div>
              <div className="text-xs text-gray-500 uppercase tracking-widest">Security Weighted</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-white">30%</div>
              <div className="text-xs text-gray-500 uppercase tracking-widest">Secret Detect</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-white">100%</div>
              <div className="text-xs text-gray-500 uppercase tracking-widest">OWASP Aligned</div>
            </div>
          </div>
        </div>

        {/* Beautiful Glassmorphic Mockup Screen */}
        <div className="flex-1 w-full max-w-lg">
          <div className="glass-panel p-6 border border-white/[0.08] relative">
            <div className="absolute -top-3 -left-3 px-3 py-1 bg-indigo-600 text-[10px] font-bold uppercase rounded-md tracking-wider shadow-md">
              LIVE DEMO
            </div>
            {/* Terminal styling */}
            <div className="flex items-center gap-1.5 pb-4 border-b border-white/[0.05]">
              <div className="w-3 h-3 rounded-full bg-red-500/80"></div>
              <div className="w-3 h-3 rounded-full bg-yellow-500/80"></div>
              <div className="w-3 h-3 rounded-full bg-green-500/80"></div>
              <span className="text-xs text-gray-500 ml-2 font-mono">agentshield-validation-pipeline.sh</span>
            </div>

            <div className="font-mono text-xs space-y-3 pt-4 text-gray-300">
              <div className="flex items-center gap-2 text-indigo-400">
                <Terminal className="w-4 h-4" />
                <span>$ agentshield scan --repo python-vulnerable-api</span>
              </div>
              <div className="text-gray-500">Cloning remote repository into temporary sandbox... Done.</div>
              <div className="text-gray-400 flex justify-between">
                <span>⚡ Static Security Analysis:</span>
                <span className="text-red-400">2 Issues found (OWASP A03)</span>
              </div>
              <div className="text-gray-400 flex justify-between">
                <span>🔑 Secret Token Scanning:</span>
                <span className="text-red-400">1 Critical Leak Detected</span>
              </div>
              <div className="text-gray-400 flex justify-between">
                <span>📦 Package Vulnerability Scan:</span>
                <span className="text-yellow-400">1 Vulnerable component</span>
              </div>

              <div className="mt-4 p-3 bg-purple-950/20 border border-purple-500/20 rounded-lg">
                <div className="flex justify-between items-center mb-1">
                  <span className="text-purple-300 font-bold">Repository Trust Score:</span>
                  <span className="text-red-400 font-bold">42.8 / 100</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-400 text-[11px]">Deployment Decision:</span>
                  <span className="text-red-400 text-[11px] font-bold uppercase bg-red-950/50 px-2 py-0.5 rounded border border-red-500/30">
                    Block Deployment
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="relative z-10 text-center py-8 border-t border-white/[0.03] text-xs text-gray-600">
        © {new Date().getFullYear()} AgentShield AI - Industry Hackathon MVP. Created under DevSecOps Guidelines.
      </footer>
    </div>
  );
}
