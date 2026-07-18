from typing import List, Dict, Any, Tuple

class AISummaryService:
    @staticmethod
    def generate_ai_report(
        repo_name: str,
        findings: List[Dict[str, Any]],
        scores: Dict[str, float]
    ) -> Tuple[str, str, str, str]:
        overall_score = scores["overall_trust_score"]

        has_critical_secret = any(f["category"] == "secret" and f["severity"] == "Critical" for f in findings)
        has_critical_security = any(f["category"] == "security" and f["severity"] in ["Critical", "High"] for f in findings)

        if overall_score >= 85 and not has_critical_secret and not has_critical_security:
            decision = "Ready to Deploy"
        elif overall_score < 60 or has_critical_secret:
            decision = "Block Deployment"
        else:
            decision = "Needs Review"

        risks_list = []
        if has_critical_secret:
            risks_list.append("Exposed hardcoded secret tokens (Critical severity) discovered in repository. Direct risk of credential theft.")
        if has_critical_security:
            risks_list.append("High/Critical Injection risks detected in source files.")

        vuln_deps = [f for f in findings if f["category"] == "dependency"]
        if vuln_deps:
            risks_list.append(f"Using {len(vuln_deps)} library dependencies with known public CVEs.")

        if not risks_list:
            if overall_score >= 95:
                risks_list.append("No immediate critical or high risks detected.")
            else:
                risks_list.append("Minor security issues and design anomalies.")

        recs_list = []
        if has_critical_secret:
            recs_list.append("Utilize environment variables or secure vault stores.")
        if has_critical_security:
            recs_list.append("Refactor unsafe query logic with parameterized queries.")
        if vuln_deps:
            recs_list.append("Apply security patches and update dependency files.")

        recs_list.append("Enable pre-commit Git hooks containing Gitleaks / Semgrep.")

        summary = (
            f"Repository '{repo_name}' was analyzed with an overall Repository Trust Score of {overall_score}/100. "
        )
        if decision == "Ready to Deploy":
            summary += "The analysis finished with flying colors. Code quality is solid."
        elif decision == "Needs Review":
            summary += "The codebase contains addressable issues."
        else:
            summary += "Vulnerabilities present extreme risk. Immediate remediation required."

        top_risks = "\n".join([f"- {r}" for r in risks_list])
        recommendations = "\n".join([f"- {r}" for r in recs_list])

        return summary, top_risks, recommendations, decision
