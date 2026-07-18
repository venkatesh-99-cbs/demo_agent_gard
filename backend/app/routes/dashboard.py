from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.app.database import get_db
from backend.app import models, schemas
from backend.app.routes.dependencies import get_current_user
from typing import Dict, Any

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("", response_model=schemas.DashboardStats)
def get_dashboard_summary(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    repos = db.query(models.Repository).filter_by(owner_id=current_user.id).all()
    repo_ids = [r.id for r in repos]

    if not repo_ids:
        return {
            "trust_score": 100.0,
            "repositories_connected": 0,
            "total_scans": 0,
            "critical_issues": 0,
            "high_issues": 0,
            "medium_issues": 0,
            "low_issues": 0,
            "recent_scans": []
        }

    scans = (
        db.query(models.Scan)
        .filter(models.Scan.repository_id.in_(repo_ids))
        .order_by(models.Scan.scanned_at.desc())
        .all()
    )

    completed_scans = [s for s in scans if s.status == "completed"]

    latest_scores = []
    for r_id in repo_ids:
        latest_scan = next((s for s in completed_scans if s.repository_id == r_id), None)
        if latest_scan:
            latest_scores.append(latest_scan.overall_trust_score)

    avg_trust_score = round(sum(latest_scores) / len(latest_scores), 1) if latest_scores else 100.0

    critical_cnt = 0
    high_cnt = 0
    medium_cnt = 0
    low_cnt = 0

    for r_id in repo_ids:
        latest_scan = next((s for s in completed_scans if s.repository_id == r_id), None)
        if latest_scan:
            for f in latest_scan.findings:
                sev = f.severity.lower()
                if sev == "critical":
                    critical_cnt += 1
                elif sev == "high":
                    high_cnt += 1
                elif sev == "medium":
                    medium_cnt += 1
                elif sev == "low" or sev == "info":
                    low_cnt += 1

    return {
        "trust_score": avg_trust_score,
        "repositories_connected": len(repos),
        "total_scans": len(scans),
        "critical_issues": critical_cnt,
        "high_issues": high_cnt,
        "medium_issues": medium_cnt,
        "low_issues": low_cnt,
        "recent_scans": [schemas.ScanResponse.model_validate(s) for s in scans[:8]]
    }
