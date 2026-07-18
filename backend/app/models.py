import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from backend.app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    github_id = Column(String, unique=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    github_token = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    repositories = relationship("Repository", back_populates="owner")

class Repository(Base):
    __tablename__ = "repositories"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String, index=True)
    full_name = Column(String, unique=True, index=True)
    clone_url = Column(String)
    default_branch = Column(String, default="main")
    language = Column(String, nullable=True)
    last_scanned_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    owner = relationship("User", back_populates="repositories")
    scans = relationship("Scan", back_populates="repository", cascade="all, delete-orphan")

class Scan(Base):
    __tablename__ = "scans"

    id = Column(Integer, primary_key=True, index=True)
    repository_id = Column(Integer, ForeignKey("repositories.id"))
    commit_sha = Column(String, nullable=True)
    branch = Column(String, default="main")
    status = Column(String, default="pending")  # pending, scanning, completed, failed

    # Trust Score details
    security_score = Column(Float, default=100.0)
    secrets_score = Column(Float, default=100.0)
    dependency_score = Column(Float, default=100.0)
    code_quality_score = Column(Float, default=100.0)
    overall_trust_score = Column(Float, default=100.0)

    deployment_decision = Column(String, default="Needs Review")  # Ready to Deploy, Needs Review, Block Deployment

    # AI generated fields
    ai_summary = Column(Text, nullable=True)
    top_risks = Column(Text, nullable=True)
    recommendations = Column(Text, nullable=True)

    scanned_at = Column(DateTime, default=datetime.datetime.utcnow)

    repository = relationship("Repository", back_populates="scans")
    findings = relationship("Finding", back_populates="scan", cascade="all, delete-orphan")

class Finding(Base):
    __tablename__ = "findings"

    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, ForeignKey("scans.id"))

    category = Column(String)  # security, secret, dependency, quality
    severity = Column(String)  # Critical, High, Medium, Low, Info
    title = Column(String)
    description = Column(Text)
    file_path = Column(String, nullable=True)
    line_number = Column(Integer, nullable=True)
    recommendation = Column(Text, nullable=True)
    owasp_mapping = Column(String, nullable=True)  # e.g., "A03:2021-Injection"
    cve_id = Column(String, nullable=True)  # For dependency vulnerabilities

    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    scan = relationship("Scan", back_populates="findings")
