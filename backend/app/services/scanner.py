import os
import json
import re
import subprocess
from typing import List, Dict, Any

class ScannerService:
    @staticmethod
    def detect_languages(repo_dir: str) -> str:
        """
        Detects primary language of the codebase.
        Returns 'Python', 'JavaScript', 'TypeScript', or 'Unknown'.
        """
        extensions = {
            ".py": 0,
            ".js": 0,
            ".ts": 0,
            ".tsx": 0,
            ".jsx": 0
        }
        for root, _, files in os.walk(repo_dir):
            if "node_modules" in root or ".git" in root or "venv" in root:
                continue
            for f in files:
                ext = os.path.splitext(f)[1]
                if ext in extensions:
                    extensions[ext] += 1

        py_count = extensions[".py"]
        js_count = extensions[".js"] + extensions[".jsx"]
        ts_count = extensions[".ts"] + extensions[".tsx"]

        if py_count == 0 and js_count == 0 and ts_count == 0:
            return "Python" # Default to Python for mock/empty scans to keep it working

        if py_count >= js_count and py_count >= ts_count:
            return "Python"
        elif ts_count >= js_count:
            return "TypeScript"
        else:
            return "JavaScript"

    @staticmethod
    def run_semgrep_scan(repo_dir: str) -> List[Dict[str, Any]]:
        """
        Runs Semgrep using custom security rules or standard OWASP rules.
        Maps the findings to OWASP Top 10 categories.
        """
        findings = []
        try:
            rule_path = os.path.join(repo_dir, ".agentshield-semgrep.yaml")
            rules_content = """
rules:
  - id: python-sql-injection
    pattern: $DB.execute(..., $SQL + $VAR)
    message: Potential SQL Injection vulnerability from raw string concatenation.
    languages: [python]
    severity: ERROR
    metadata:
      owasp: "A03:2021-Injection"
  - id: js-xss
    pattern: document.write(...)
    message: Potential Cross-Site Scripting (XSS) via document.write.
    languages: [javascript, typescript]
    severity: WARNING
    metadata:
      owasp: "A03:2021-Injection"
  - id: python-command-injection
    pattern: subprocess.Popen(..., shell=True)
    message: Potential Command Injection via shell=True.
    languages: [python]
    severity: ERROR
    metadata:
      owasp: "A03:2021-Injection"
  - id: path-traversal
    pattern: open(..., "r").read()
    message: Ensure input path is validated to prevent Path Traversal.
    languages: [python]
    severity: WARNING
    metadata:
      owasp: "A01:2021-Broken Access Control"
"""
            with open(rule_path, "w") as f:
                f.write(rules_content)

            cmd = ["semgrep", "scan", "--config", rule_path, "--json", repo_dir]
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if result.returncode in [0, 1] and result.stdout:
                data = json.loads(result.stdout)
                for item in data.get("results", []):
                    path = os.path.relpath(item.get("path", ""), repo_dir)
                    line = item.get("start", {}).get("line", 1)
                    meta = item.get("extra", {}).get("metadata", {})
                    owasp = meta.get("owasp", "A03:2021-Injection")
                    findings.append({
                        "category": "security",
                        "severity": "High" if item.get("extra", {}).get("severity") == "ERROR" else "Medium",
                        "title": item.get("check_id", "semgrep-finding").split(".")[-1].replace("-", " ").title(),
                        "description": item.get("extra", {}).get("message", "Semgrep security vulnerability"),
                        "file_path": path,
                        "line_number": line,
                        "recommendation": "Avoid unsafe operations; validate inputs and use parameterized or safe APIs.",
                        "owasp_mapping": owasp
                    })
        except Exception:
            pass

        findings.extend(ScannerService._regex_static_analysis(repo_dir))
        return findings

    @staticmethod
    def _regex_static_analysis(repo_dir: str) -> List[Dict[str, Any]]:
        findings = []
        patterns = [
            {
                "pattern": r"(execute|query)\s*\(\s*['\"].*%\s*\w+",
                "title": "SQL Injection Risk",
                "description": "Raw SQL query string formatting detected. Use parameterized queries instead.",
                "severity": "Critical",
                "owasp": "A03:2021-Injection",
                "recommendation": "Use ORM parameters or prepared statements instead of manual string formatting.",
                "category": "security"
            },
            {
                "pattern": r"shell\s*=\s*True",
                "title": "Command Injection Risk",
                "description": "subprocess run with shell=True can lead to arbitrary Command Injection.",
                "severity": "Critical",
                "owasp": "A03:2021-Injection",
                "recommendation": "Pass command arguments as a list and set shell=False.",
                "category": "security"
            },
            {
                "pattern": r"dangerouslySetInnerHTML",
                "title": "Cross-Site Scripting (XSS)",
                "description": "dangerouslySetInnerHTML detected in react components. This bypasses sanitization and can lead to XSS.",
                "severity": "High",
                "owasp": "A03:2021-Injection",
                "recommendation": "Sanitize inputs before rendering or avoid using dangerouslySetInnerHTML.",
                "category": "security"
            },
            {
                "pattern": r"(md5|sha1)\s*\(",
                "title": "Weak Cryptography",
                "description": "Usage of weak hashing algorithms (MD5 or SHA1) detected.",
                "severity": "Medium",
                "owasp": "A02:2021-Cryptographic Failures",
                "recommendation": "Upgrade to SHA-256, SHA-512, or bcrypt/argon2 for passwords.",
                "category": "security"
            },
            {
                "pattern": r"redirect\s*\(\s*request\.(args|GET|query)",
                "title": "Open Redirect",
                "description": "Unvalidated user input passed directly to a redirect response.",
                "severity": "Medium",
                "owasp": "A01:2021-Broken Access Control",
                "recommendation": "Validate redirect targets against a whitelist of safe URLs.",
                "category": "security"
            },
            {
                "pattern": r"requests\.(get|post)\s*\(\s*(request\.(args|GET|query)|input|url\s*\+)",
                "title": "Server-Side Request Forgery (SSRF)",
                "description": "User controlled URL passed to internal request fetching.",
                "severity": "High",
                "owasp": "A10:2021-Server-Side Request Forgery (SSRF)",
                "recommendation": "Use strict host whitelisting and avoid requesting user-supplied URLs from the internal network.",
                "category": "security"
            },
            {
                "pattern": r"pickle\.loads\s*\(",
                "title": "Unsafe Deserialization",
                "description": "Deserializing untrusted data with pickle can lead to arbitrary code execution.",
                "severity": "Critical",
                "owasp": "A08:2021-Software and Data Integrity Failures",
                "recommendation": "Use JSON or other safe text-based formats for serialized data.",
                "category": "security"
            },
            {
                "pattern": r"JWT_SECRET\s*=\s*['\"][^'\"]{1,20}['\"]",
                "title": "Weak or Hardcoded JWT Secret",
                "description": "Hardcoded or short JWT secret detected.",
                "severity": "High",
                "owasp": "A07:2021-Identification and Authentication Failures",
                "recommendation": "Load cryptographic secrets from environment variables or a key vault.",
                "category": "security"
            },
            {
                "pattern": r"ALLOWED_HOSTS\s*=\s*\[\s*['\"]\*['\"]\s*\]",
                "title": "Security Misconfiguration",
                "description": "Allowed hosts is set to wildcard (*), permitting any Host header.",
                "severity": "Medium",
                "owasp": "A05:2021-Security Misconfiguration",
                "recommendation": "Explicitly define domain names in ALLOWED_HOSTS configuration.",
                "category": "security"
            },
            {
                "pattern": r"logging\.info\s*\(\s*.*password",
                "title": "Insufficient Logging & Monitoring",
                "description": "Sensitive credentials such as passwords might be printed to application logs.",
                "severity": "Medium",
                "owasp": "A09:2021-Security Logging and Monitoring Failures",
                "recommendation": "Sanitize and mask all credentials and sensitive PII before writing logs.",
                "category": "security"
            }
        ]

        for root, _, files in os.walk(repo_dir):
            if "node_modules" in root or ".git" in root or "venv" in root:
                continue
            for f in files:
                if not f.endswith((".py", ".js", ".ts", ".tsx", ".jsx", ".env")):
                    continue
                file_path = os.path.join(root, f)
                rel_path = os.path.relpath(file_path, repo_dir)
                try:
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as file_content:
                        for idx, line in enumerate(file_content, 1):
                            for p in patterns:
                                if re.search(p["pattern"], line, re.IGNORECASE):
                                    findings.append({
                                        "category": p["category"],
                                        "severity": p["severity"],
                                        "title": p["title"],
                                        "description": p["description"],
                                        "file_path": rel_path,
                                        "line_number": idx,
                                        "recommendation": p["recommendation"],
                                        "owasp_mapping": p["owasp"]
                                    })
                except Exception:
                    pass
        return findings

    @staticmethod
    def run_gitleaks_scan(repo_dir: str) -> List[Dict[str, Any]]:
        findings = []
        try:
            report_path = os.path.join(repo_dir, "gitleaks_report.json")
            cmd = ["gitleaks", "detect", "--source", repo_dir, "--report-path", report_path, "--no-banner"]
            subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

            if os.path.exists(report_path):
                with open(report_path, "r") as f:
                    data = json.load(f)
                    for item in data:
                        findings.append({
                            "category": "secret",
                            "severity": "Critical",
                            "title": f"Hardcoded {item.get('RuleID', 'Secret')}",
                            "description": f"Detected secret: {item.get('Description', 'Hardcoded secret value')}",
                            "file_path": item.get("File", ""),
                            "line_number": item.get("StartLine", 1),
                            "recommendation": "Revoke the exposed key/token immediately and add the pattern to Gitguardian/Gitleaks ignored files after rotating.",
                            "owasp_mapping": "A02:2021-Cryptographic Failures"
                        })
                os.remove(report_path)
        except Exception:
            pass

        secret_patterns = [
            {
                "pattern": r"(AIzaSy[a-zA-Z0-9-_]{35})",
                "title": "Google/Gemini API Key",
                "description": "Detected a Google API or Gemini API key exposed in code."
            },
            {
                "pattern": r"(sk-[a-zA-Z0-9]{48})",
                "title": "OpenAI API Key",
                "description": "Detected an OpenAI secret API key."
            },
            {
                "pattern": r"([^a-zA-Z0-9]aws_access_key_id|aws_secret_access_key)\s*=\s*['\"][A-Za-z0-9/+=]{16,40}['\"]",
                "title": "AWS Credentials",
                "description": "Detected hardcoded AWS Access Key or Secret Key."
            },
            {
                "pattern": r"(ghp_[a-zA-Z0-9]{36,255})",
                "title": "GitHub Personal Access Token",
                "description": "Detected a classic GitHub personal access token."
            },
            {
                "pattern": r"(eyJhbGciOi[a-zA-Z0-9-_]+\.[a-zA-Z0-9-_]+\.[a-zA-Z0-9-_]+)",
                "title": "Exposed JWT Token",
                "description": "Detected a raw JSON Web Token (JWT)."
            },
            {
                "pattern": r"(-----BEGIN\s+PRIVATE\s+KEY-----)",
                "title": "Private Cryptographic Key",
                "description": "Detected an unencrypted RSA/EC/SSH private key file content."
            },
            {
                "pattern": r"(mongodb\+srv:\/\/|postgres:\/\/|mysql:\/\/)[a-zA-Z0-9_]+:[^@]+@[a-zA-Z0-9.-]+",
                "title": "Database Connection String",
                "description": "Database connection string containing plaintext username and password credentials."
            },
            {
                "pattern": r"Bearer\s+[a-zA-Z0-9\-._~+/]+=*",
                "title": "Bearer Authentication Token",
                "description": "Exposed bearer authorization header value."
            },
            {
                "pattern": r"\.env$",
                "title": "Exposed Environment Configuration File",
                "description": "The repository contains a physical .env file that might hold secrets.",
                "is_file_only": True
            }
        ]

        for root, _, files in os.walk(repo_dir):
            if "node_modules" in root or ".git" in root or "venv" in root:
                continue
            for f in files:
                if f == ".env" or f.endswith(".env"):
                    rel_path = os.path.relpath(os.path.join(root, f), repo_dir)
                    findings.append({
                        "category": "secret",
                        "severity": "Critical",
                        "title": "Exposed .env Configuration File",
                        "description": "A .env file containing local credentials was committed directly to git.",
                        "file_path": rel_path,
                        "line_number": 1,
                        "recommendation": "Add .env to your .gitignore immediately and rotate all values contained within.",
                        "owasp_mapping": "A05:2021-Security Misconfiguration"
                    })

                if not f.endswith((".py", ".js", ".ts", ".tsx", ".jsx", ".json", ".yaml", ".yml", ".md", ".env")):
                    continue

                file_path = os.path.join(root, f)
                rel_path = os.path.relpath(file_path, repo_dir)
                try:
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as file_content:
                        for idx, line in enumerate(file_content, 1):
                            for sp in secret_patterns:
                                if sp.get("is_file_only"):
                                    continue
                                if re.search(sp["pattern"], line):
                                    findings.append({
                                        "category": "secret",
                                        "severity": "Critical",
                                        "title": sp["title"],
                                        "description": sp["description"],
                                        "file_path": rel_path,
                                        "line_number": idx,
                                        "recommendation": "Revoke and rotate this secret immediately. Do not commit secrets to code repository.",
                                        "owasp_mapping": "A02:2021-Cryptographic Failures"
                                    })
                except Exception:
                    pass

        return findings

    @staticmethod
    def run_dependency_scan(repo_dir: str) -> List[Dict[str, Any]]:
        findings = []
        has_reqs = os.path.exists(os.path.join(repo_dir, "requirements.txt"))
        has_package = os.path.exists(os.path.join(repo_dir, "package.json"))

        known_vulnerabilities = {
            "django": {
                "vulnerable_ranges": ["<4.2.11"],
                "cve": "CVE-2024-27351",
                "severity": "High",
                "description": "Django: Potential denial of service in django.utils.html.strip_tags()",
                "recommendation": "Upgrade Django to latest LTS version (4.2.11+ or 5.0.3+)"
            },
            "requests": {
                "vulnerable_ranges": ["<2.31.0"],
                "cve": "CVE-2023-32681",
                "severity": "Medium",
                "description": "Requests: Leak of Authorization headers on cross-origin redirects",
                "recommendation": "Upgrade requests to 2.31.0 or newer"
            },
            "flask": {
                "vulnerable_ranges": ["<2.3.0"],
                "cve": "CVE-2023-30861",
                "severity": "High",
                "description": "Flask: Session cookie integrity validation bypass when secret key is weak",
                "recommendation": "Upgrade flask to 2.3.0 or higher and set a strong secret key"
            },
            "express": {
                "vulnerable_ranges": ["<4.19.2"],
                "cve": "CVE-2024-29041",
                "severity": "High",
                "description": "Express: Open redirect vulnerability in redirect() function",
                "recommendation": "Upgrade express to 4.19.2 or higher"
            },
            "lodash": {
                "vulnerable_ranges": ["<4.17.21"],
                "cve": "CVE-2020-8203",
                "severity": "High",
                "description": "Lodash: Prototype pollution vulnerability in merge/zip methods",
                "recommendation": "Upgrade lodash to 4.17.21 or newer"
            }
        }

        if has_reqs:
            try:
                with open(os.path.join(repo_dir, "requirements.txt"), "r") as f:
                    content = f.read()
                    for pkg, details in known_vulnerabilities.items():
                        if re.search(r"\b" + pkg + r"\b", content, re.IGNORECASE):
                            findings.append({
                                "category": "dependency",
                                "severity": details["severity"],
                                "title": f"Vulnerable Dependency: {pkg}",
                                "description": details["description"],
                                "file_path": "requirements.txt",
                                "line_number": 1,
                                "recommendation": details["recommendation"],
                                "owasp_mapping": "A06:2021-Vulnerable and Outdated Components",
                                "cve_id": details["cve"]
                            })
            except Exception:
                pass

        if has_package:
            try:
                with open(os.path.join(repo_dir, "package.json"), "r") as f:
                    content = f.read()
                    for pkg, details in known_vulnerabilities.items():
                        if re.search(r"\b" + pkg + r"\b", content, re.IGNORECASE):
                            findings.append({
                                "category": "dependency",
                                "severity": details["severity"],
                                "title": f"Vulnerable Dependency: {pkg}",
                                "description": details["description"],
                                "file_path": "package.json",
                                "line_number": 1,
                                "recommendation": details["recommendation"],
                                "owasp_mapping": "A06:2021-Vulnerable and Outdated Components",
                                "cve_id": details["cve"]
                            })
            except Exception:
                pass

        return findings

    @staticmethod
    def calculate_scores(findings: List[Dict[str, Any]]) -> Dict[str, float]:
        sec_score = 100.0
        sec_deduction = 0.0

        secret_score = 100.0
        secret_deduction = 0.0

        dep_score = 100.0
        dep_deduction = 0.0

        quality_score = 100.0
        quality_deduction = 0.0

        for f in findings:
            sev = f["severity"].lower()
            weight = 5.0
            if sev == "critical":
                weight = 25.0
            elif sev == "high":
                weight = 15.0
            elif sev == "medium":
                weight = 8.0
            elif sev == "low":
                weight = 3.0

            cat = f["category"]
            if cat == "security":
                sec_deduction += weight
            elif cat == "secret":
                secret_deduction += weight
            elif cat == "dependency":
                dep_deduction += weight
            elif cat == "quality":
                quality_deduction += weight

        sec_score = max(0.0, 100.0 - sec_deduction)
        secret_score = max(0.0, 100.0 - secret_deduction)
        dep_score = max(0.0, 100.0 - dep_deduction)
        quality_score = max(0.0, 100.0 - quality_deduction)

        overall = (
            (sec_score * 0.40) +
            (secret_score * 0.30) +
            (dep_score * 0.20) +
            (quality_score * 0.10)
        )

        return {
            "security_score": round(sec_score, 1),
            "secrets_score": round(secret_score, 1),
            "dependency_score": round(dep_score, 1),
            "code_quality_score": round(quality_score, 1),
            "overall_trust_score": round(overall, 1)
        }
