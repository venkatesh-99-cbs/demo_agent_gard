from pydantic import BaseModel, ConfigDict
from typing import List, Optional, Dict, Any
from datetime import datetime

class UserBase(BaseModel):
    username: str
    email: Optional[str] = None
    avatar_url: Optional[str] = None

class UserResponse(UserBase):
    id: int
    github_id: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class RepositoryBase(BaseModel):
    name: str
    full_name: str
    clone_url: str
    default_branch: str = "main"

class RepositoryResponse(RepositoryBase):
    id: int
    owner_id: int
    language: Optional[str] = None
    last_scanned_at: Optional[datetime] = None
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class FindingBase(BaseModel):
    category: str
    severity: str
    title: str
    description: str
    file_path: Optional[str] = None
    line_number: Optional[int] = None
    recommendation: Optional[str] = None
    owasp_mapping: Optional[str] = None
    cve_id: Optional[str] = None

class FindingResponse(FindingBase):
    id: int
    scan_id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class ScanResponse(BaseModel):
    id: int
    repository_id: int
    commit_sha: Optional[str] = None
    branch: str
    status: str
    security_score: float
    secrets_score: float
    dependency_score: float
    code_quality_score: float
    overall_trust_score: float
    deployment_decision: str
    ai_summary: Optional[str] = None
    top_risks: Optional[str] = None
    recommendations: Optional[str] = None
    scanned_at: datetime
    model_config = ConfigDict(from_attributes=True)

class ScanDetailResponse(ScanResponse):
    findings: List[FindingResponse]
    repository: RepositoryResponse
    model_config = ConfigDict(from_attributes=True)

class DashboardStats(BaseModel):
    trust_score: float
    repositories_connected: int
    total_scans: int
    critical_issues: int
    high_issues: int
    medium_issues: int
    low_issues: int
    recent_scans: List[ScanResponse]
    model_config = ConfigDict(from_attributes=True)
