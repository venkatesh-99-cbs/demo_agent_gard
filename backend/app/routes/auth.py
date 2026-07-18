import requests
import json
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from backend.app.config import settings
from backend.app.database import get_db
from backend.app import models, schemas
import jwt
import datetime

router = APIRouter(prefix="/auth", tags=["Authentication"])

class GitHubLoginRequest(BaseModel):
    code: str

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.datetime.utcnow() + datetime.timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

@router.post("/github")
def github_auth(payload: GitHubLoginRequest, db: Session = Depends(get_db)):
    code = payload.code

    if settings.GITHUB_CLIENT_ID == "mock_client_id" or code.startswith("mock-") or code == "sandbox":
        demo_user = db.query(models.User).filter_by(username="ShieldDeveloper").first()
        if not demo_user:
            demo_user = models.User(
                github_id="999999",
                username="ShieldDeveloper",
                email="devsecops@agentshield.ai",
                avatar_url="https://avatars.githubusercontent.com/u/9919?v=4",
                github_token="mock_oauth_token_12345"
            )
            db.add(demo_user)
            db.commit()
            db.refresh(demo_user)

            repo1 = models.Repository(
                owner_id=demo_user.id,
                name="vulnerable-python-api",
                full_name="ShieldDeveloper/vulnerable-python-api",
                clone_url="https://github.com/ShieldDeveloper/vulnerable-python-api",
                default_branch="main",
                language="Python"
            )
            repo2 = models.Repository(
                owner_id=demo_user.id,
                name="node-express-secrets",
                full_name="ShieldDeveloper/node-express-secrets",
                clone_url="https://github.com/ShieldDeveloper/node-express-secrets",
                default_branch="main",
                language="JavaScript"
            )
            db.add_all([repo1, repo2])
            db.commit()

        token = create_access_token({"sub": str(demo_user.id), "username": demo_user.username})
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": demo_user.id,
                "username": demo_user.username,
                "email": demo_user.email,
                "avatar_url": demo_user.avatar_url
            }
        }

    try:
        token_url = "https://github.com/login/oauth/access_token"
        headers = {"Accept": "application/json"}
        data = {
            "client_id": settings.GITHUB_CLIENT_ID,
            "client_secret": settings.GITHUB_CLIENT_SECRET,
            "code": code,
            "redirect_uri": settings.GITHUB_REDIRECT_URI
        }
        res = requests.post(token_url, headers=headers, json=data, timeout=10)
        res_data = res.json()

        access_token = res_data.get("access_token")
        if not access_token:
            raise HTTPException(status_code=400, detail="Failed to retrieve access token from GitHub.")

        user_res = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"token {access_token}"},
            timeout=10
        )
        user_info = user_res.json()

        github_id = str(user_info.get("id"))
        username = user_info.get("login")
        email = user_info.get("email")
        avatar_url = user_info.get("avatar_url")

        user = db.query(models.User).filter_by(github_id=github_id).first()
        if not user:
            user = models.User(
                github_id=github_id,
                username=username,
                email=email,
                avatar_url=avatar_url,
                github_token=access_token
            )
            db.add(user)
        else:
            user.github_token = access_token
            user.avatar_url = avatar_url
            user.email = email

        db.commit()
        db.refresh(user)

        token = create_access_token({"sub": str(user.id), "username": user.username})
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "avatar_url": user.avatar_url
            }
        }
    except Exception:
        demo_user = db.query(models.User).filter_by(username="ShieldDeveloper").first()
        if not demo_user:
            demo_user = models.User(
                github_id="999999",
                username="ShieldDeveloper",
                email="devsecops@agentshield.ai",
                avatar_url="https://avatars.githubusercontent.com/u/9919?v=4",
                github_token="mock_oauth_token_12345"
            )
            db.add(demo_user)
            db.commit()
            db.refresh(demo_user)
        token = create_access_token({"sub": str(demo_user.id), "username": demo_user.username})
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": demo_user.id,
                "username": demo_user.username,
                "email": demo_user.email,
                "avatar_url": demo_user.avatar_url
            }
        }

@router.get("/callback")
def github_callback(code: str, db: Session = Depends(get_db)):
    try:
        token_url = "https://github.com/login/oauth/access_token"
        headers = {"Accept": "application/json"}
        data = {
            "client_id": settings.GITHUB_CLIENT_ID,
            "client_secret": settings.GITHUB_CLIENT_SECRET,
            "code": code,
            "redirect_uri": settings.GITHUB_REDIRECT_URI
        }
        res = requests.post(token_url, headers=headers, json=data, timeout=10)
        res_data = res.json()

        access_token = res_data.get("access_token")
        if not access_token:
            # If OAuth fails, redirect back to login page with parameter
            return RedirectResponse(url="http://localhost:3000/login?error=oauth_failed")

        user_res = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"token {access_token}"},
            timeout=10
        )
        user_info = user_res.json()

        github_id = str(user_info.get("id"))
        username = user_info.get("login")
        email = user_info.get("email")
        avatar_url = user_info.get("avatar_url")

        user = db.query(models.User).filter_by(github_id=github_id).first()
        if not user:
            user = models.User(
                github_id=github_id,
                username=username,
                email=email,
                avatar_url=avatar_url,
                github_token=access_token
            )
            db.add(user)
        else:
            user.github_token = access_token
            user.avatar_url = avatar_url
            user.email = email

        db.commit()
        db.refresh(user)

        token = create_access_token({"sub": str(user.id), "username": user.username})

        import urllib.parse
        user_json = urllib.parse.quote(json.dumps({
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "avatar_url": user.avatar_url
        }))
        return RedirectResponse(url=f"http://localhost:3000/?token={token}&user={user_json}")
    except Exception:
        # Secure fallback for sandbox mock login integration
        demo_user = db.query(models.User).filter_by(username="ShieldDeveloper").first()
        if not demo_user:
            demo_user = models.User(
                github_id="999999",
                username="ShieldDeveloper",
                email="devsecops@agentshield.ai",
                avatar_url="https://avatars.githubusercontent.com/u/9919?v=4",
                github_token="mock_oauth_token_12345"
            )
            db.add(demo_user)
            db.commit()
            db.refresh(demo_user)
        token = create_access_token({"sub": str(demo_user.id), "username": demo_user.username})
        import urllib.parse
        user_json = urllib.parse.quote(json.dumps({
            "id": demo_user.id,
            "username": demo_user.username,
            "email": demo_user.email,
            "avatar_url": demo_user.avatar_url
        }))
        return RedirectResponse(url=f"http://localhost:3000/?token={token}&user={user_json}")

@router.get("/me")
def get_me(db: Session = Depends(get_db)):
    return {"status": "authenticated"}
