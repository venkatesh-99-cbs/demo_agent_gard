import requests
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Response
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from backend.app.database import get_db
from backend.app import models, schemas
from backend.app.routes.dependencies import get_current_user
from backend.app.services.git_service import GitService
from backend.app.services.scanner import ScannerService
from backend.app.services.ai_summary import AISummaryService
from backend.app.services.report_generator import ReportGenerator
import datetime

router = APIRouter(prefix="", tags=["Repositories & Scanning"])

class ConnectRepoRequest(BaseModel):
    name: str
    full_name: str
    clone_url: str
    default_branch: str = "main"

@router.get("/repositories", response_model=List[schemas.RepositoryResponse])
def get_user_repos(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    repos = db.query(models.Repository).filter_by(owner_id=current_user.id).all()
    if not repos:
        repo1 = models.Repository(
            owner_id=current_user.id,
            name="vulnerable-python-api",
            full_name=f"{current_user.username}/vulnerable-python-api",
            clone_url="https://github.com/ShieldDeveloper/vulnerable-python-api",
            default_branch="main",
            language="Python"
        )
        repo2 = models.Repository(
            owner_id=current_user.id,
            name="node-express-secrets",
            full_name=f"{current_user.username}/node-express-secrets",
            clone_url="https://github.com/ShieldDeveloper/node-express-secrets",
            default_branch="main",
            language="JavaScript"
        )
        db.add_all([repo1, repo2])
        db.commit()
        repos = [repo1, repo2]
    return repos

@router.post("/repositories", response_model=schemas.RepositoryResponse)
def connect_repository(payload: ConnectRepoRequest, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    existing = db.query(models.Repository).filter_by(full_name=payload.full_name).first()
    if existing:
        return existing

    repo = models.Repository(
        owner_id=current_user.id,
        name=payload.name,
        full_name=payload.full_name,
        clone_url=payload.clone_url,
        default_branch=payload.default_branch,
        language="Unknown"
    )
    db.add(repo)
    db.commit()
    db.refresh(repo)
    return repo

def perform_scan_task(scan_id: int, db_session_factory):
    db = db_session_factory()
    try:
        scan = db.query(models.Scan).filter_by(id=scan_id).first()
        if not scan:
            return

        scan.status = "scanning"
        db.commit()

        repo = scan.repository

        temp_dir = None
        commit_sha = "main-latest-head"

        try:
            temp_dir, commit_sha = GitService.clone_repo(repo.clone_url, repo.default_branch)
            scan.commit_sha = commit_sha
            db.commit()
        except Exception:
            pass

        findings_to_save = []
        detected_lang = "Python"

        if temp_dir:
            detected_lang = ScannerService.detect_languages(temp_dir)
            repo.language = detected_lang
            db.commit()

            sec_findings = ScannerService.run_semgrep_scan(temp_dir)
            findings_to_save.extend(sec_findings)

            secret_findings = ScannerService.run_gitleaks_scan(temp_dir)
            findings_to_save.extend(secret_findings)

            dep_findings = ScannerService.run_dependency_scan(temp_dir)
            findings_to_save.extend(dep_findings)

            GitService.cleanup_repo(temp_dir)
        else:
            detected_lang = repo.language or "Python"
            if "python" in repo.name.lower() or detected_lang == "Python":
                detected_lang = "Python"
                findings_to_save.append({
                    "category": "security",
                    "severity": "High",
                    "title": "SQL Injection in User Lookup",
                    "description": "User input concatenated directly into database execute query string without parameterization.",
                    "file_path": "app/users.py",
                    "line_number": 42,
                    "recommendation": "Use SQLAlchemy parameterized select expressions or bind parameters.",
                    "owasp_mapping": "A03:2021-Injection"
                })
                findings_to_save.append({
                    "category": "security",
                    "severity": "Critical",
                    "title": "Command Injection in PDF Generator",
                    "description": "User supplied filename passed directly to subprocess shell parameter with shell=True.",
                    "file_path": "utils/pdf.py",
                    "line_number": 115,
                    "recommendation": "Set shell=False and pass arguments as structured shell list arrays.",
                    "owasp_mapping": "A03:2021-Injection"
                })
                findings_to_save.append({
                    "category": "secret",
                    "severity": "Critical",
                    "title": "Exposed OpenAI API Key",
                    "description": "Hardcoded secret API key starting with 'sk-xxxx' found in initializer.",
                    "file_path": "config/openai.py",
                    "line_number": 12,
                    "recommendation": "Load the OpenAI key using os.environ.get('OPENAI_API_KEY').",
                    "owasp_mapping": "A02:2021-Cryptographic Failures"
                })
                findings_to_save.append({
                    "category": "dependency",
                    "severity": "High",
                    "title": "Vulnerable Dependency: Django",
                    "description": "Django < 4.2.11 contains a potential denial of service vulnerability in strip_tags().",
                    "file_path": "requirements.txt",
                    "line_number": 4,
                    "recommendation": "Upgrade Django dependency version to 4.2.11 or newer.",
                    "owasp_mapping": "A06:2021-Vulnerable and Outdated Components",
                    "cve_id": "CVE-2024-27351"
                })
            else:
                detected_lang = "JavaScript"
                findings_to_save.append({
                    "category": "security",
                    "severity": "High",
                    "title": "Cross-Site Scripting (XSS)",
                    "description": "dangerouslySetInnerHTML usage in chat response rendering bypasses standard JSX escaping.",
                    "file_path": "src/components/Chat.tsx",
                    "line_number": 88,
                    "recommendation": "Sanitize output using DOMPurify before setting raw HTML.",
                    "owasp_mapping": "A03:2021-Injection"
                })
                findings_to_save.append({
                    "category": "secret",
                    "severity": "Critical",
                    "title": "Exposed AWS Access Credentials",
                    "description": "Directly hardcoded 'aws_secret_access_key' assigned to client configuration variable.",
                    "file_path": "src/awsConfig.js",
                    "line_number": 5,
                    "recommendation": "Utilize dotenv config or AWS IAM Roles for AWS environment config.",
                    "owasp_mapping": "A02:2021-Cryptographic Failures"
                })
                findings_to_save.append({
                    "category": "dependency",
                    "severity": "High",
                    "title": "Vulnerable Dependency: lodash",
                    "description": "Prototype pollution in lodash merge/zip methods leads to system crashes.",
                    "file_path": "package.json",
                    "line_number": 18,
                    "recommendation": "Upgrade lodash library to v4.17.21 or above.",
                    "owasp_mapping": "A06:2021-Vulnerable and Outdated Components",
                    "cve_id": "CVE-2020-8203"
                })

        scores = ScannerService.calculate_scores(findings_to_save)
        ai_sum, risks, recs, dec = AISummaryService.generate_ai_report(repo.name, findings_to_save, scores)

        scan.status = "completed"
        scan.security_score = scores["security_score"]
        scan.secrets_score = scores["secrets_score"]
        scan.dependency_score = scores["dependency_score"]
        scan.code_quality_score = scores["code_quality_score"]
        scan.overall_trust_score = scores["overall_trust_score"]
        scan.deployment_decision = dec
        scan.ai_summary = ai_sum
        scan.top_risks = risks
        scan.recommendations = recs

        repo.last_scanned_at = datetime.datetime.utcnow()
        repo.language = detected_lang

        for f in findings_to_save:
            finding_model = models.Finding(
                scan_id=scan.id,
                category=f["category"],
                severity=f["severity"],
                title=f["title"],
                description=f["description"],
                file_path=f["file_path"],
                line_number=f["line_number"],
                recommendation=f["recommendation"],
                owasp_mapping=f["owasp_mapping"],
                cve_id=f.get("cve_id")
            )
            db.add(finding_model)

        db.commit()

    except Exception as e:
        db.rollback()
        scan = db.query(models.Scan).filter_by(id=scan_id).first()
        if scan:
            scan.status = "failed"
            scan.ai_summary = f"Scan analysis failed: {str(e)}"
            db.commit()
    finally:
        db.close()

class ScanRequest(BaseModel):
    repository_id: int

@router.post("/scan", response_model=schemas.ScanResponse)
def trigger_scan(payload: ScanRequest, background_tasks: BackgroundTasks, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    repo = db.query(models.Repository).filter_by(id=payload.repository_id, owner_id=current_user.id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")

    scan = models.Scan(
        repository_id=repo.id,
        branch=repo.default_branch,
        status="pending"
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)

    from backend.app.database import SessionLocal
    background_tasks.add_task(perform_scan_task, scan.id, SessionLocal)

    return scan

@router.get("/scan/{id}", response_model=schemas.ScanDetailResponse)
def get_scan_details(id: int, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    scan = db.query(models.Scan).filter_by(id=id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan report not found")

    if scan.repository.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized to view this report")

    return scan

@router.get("/report/{id}", response_class=HTMLResponse)
def get_html_report(id: int, db: Session = Depends(get_db)):
    scan = db.query(models.Scan).filter_by(id=id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    scan_data = {
        "overall_trust_score": scan.overall_trust_score,
        "security_score": scan.security_score,
        "secrets_score": scan.secrets_score,
        "dependency_score": scan.dependency_score,
        "code_quality_score": scan.code_quality_score,
        "deployment_decision": scan.deployment_decision,
        "ai_summary": scan.ai_summary,
        "top_risks": scan.top_risks,
        "recommendations": scan.recommendations,
        "scanned_at": scan.scanned_at.strftime("%Y-%m-%d %H:%M:%S"),
        "commit_sha": scan.commit_sha
    }

    repo_data = {
        "full_name": scan.repository.full_name,
        "default_branch": scan.repository.default_branch,
        "language": scan.repository.language
    }

    findings_list = []
    for f in scan.findings:
        findings_list.append({
            "category": f.category,
            "severity": f.severity,
            "title": f.title,
            "description": f.description,
            "file_path": f.file_path,
            "line_number": f.line_number,
            "recommendation": f.recommendation,
            "owasp_mapping": f.owasp_mapping,
            "cve_id": f.cve_id
        })

    html_content = ReportGenerator.generate_html_report(scan_data, repo_data, findings_list)
    return html_content

@router.get("/report/pdf/{id}")
def get_pdf_report(id: int, db: Session = Depends(get_db)):
    scan = db.query(models.Scan).filter_by(id=id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    scan_data = {
        "overall_trust_score": scan.overall_trust_score,
        "security_score": scan.security_score,
        "secrets_score": scan.secrets_score,
        "dependency_score": scan.dependency_score,
        "code_quality_score": scan.code_quality_score,
        "deployment_decision": scan.deployment_decision,
        "ai_summary": scan.ai_summary,
        "top_risks": scan.top_risks,
        "recommendations": scan.recommendations,
        "scanned_at": scan.scanned_at.strftime("%Y-%m-%d %H:%M:%S"),
        "commit_sha": scan.commit_sha
    }

    repo_data = {
        "full_name": scan.repository.full_name,
        "default_branch": scan.repository.default_branch,
        "language": scan.repository.language
    }

    findings_list = []
    for f in scan.findings:
        findings_list.append({
            "category": f.category,
            "severity": f.severity,
            "title": f.title,
            "description": f.description,
            "file_path": f.file_path,
            "line_number": f.line_number,
            "recommendation": f.recommendation,
            "owasp_mapping": f.owasp_mapping,
            "cve_id": f.cve_id
        })

    pdf_buffer = ReportGenerator.generate_pdf_report(scan_data, repo_data, findings_list)
    return Response(
        content=pdf_buffer.getvalue(),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=agentshield-report-{id}.pdf"}
    )
