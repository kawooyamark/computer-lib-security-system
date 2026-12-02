from fastapi import APIRouter, HTTPException
from sqlmodel import select
from database import SessionDep
from models import ActivityLog, ActivityLogCreate, BlockedRule, Computer

router = APIRouter(prefix="/logs", tags=["Activity & Monitoring"])

DEFAULT_BLOCKED = [
    ("game", "Gaming"),
    ("roblox", "Gaming"),
    ("tiktok", "Social Media"),
    ("facebook", "Social Media"),
    ("instagram", "Social Media"),
    ("youtube", "Video Streaming"),
    ("netflix", "Video Streaming"),
    ("vpn", "Bypass / Proxy"),
    ("proxy", "Bypass / Proxy"),
    ("bet", "Betting"),
]


def seed_default_rules(session: SessionDep):
    existing = session.exec(select(BlockedRule)).first()
    if not existing:
        for kw, cat in DEFAULT_BLOCKED:
            session.add(BlockedRule(keyword=kw, category=cat))
        session.commit()


@router.post("/", response_model=ActivityLog)
def record_activity(log_in: ActivityLogCreate, session: SessionDep):
    pc = session.get(Computer, log_in.computer_id)
    if not pc:
        raise HTTPException(status_code=404, detail="Lab computer not found")

    seed_default_rules(session)
    rules = session.exec(select(BlockedRule)).all()

    # Intelligent Misuse Detection Check
    activity_lower = log_in.app_or_url.lower()
    is_misuse = False
    alert_reason = None

    for rule in rules:
        if rule.keyword.lower() in activity_lower:
            is_misuse = True
            alert_reason = f"Blocked {rule.category}: matched '{rule.keyword}'"
            break

    # Save log entry
    db_log = ActivityLog(
        **log_in.model_dump(),
        is_misuse=is_misuse,
        alert_reason=alert_reason,
    )
    session.add(db_log)

    # Automatically update the lab PC's live status
    pc.current_student = f"{log_in.student_name} ({log_in.student_class})"
    pc.status = "Flagged" if is_misuse else "Active"
    session.add(pc)

    session.commit()
    session.refresh(db_log)
    return db_log


@router.get("/", response_model=list[ActivityLog])
def get_activity_logs(misuse_only: bool = False, session: SessionDep = None):
    query = select(ActivityLog).order_by(ActivityLog.id.desc())
    if misuse_only:
        query = query.where(ActivityLog.is_misuse == True)
    return session.exec(query).all()


@router.get("/stats")
def get_lab_optimization_stats(session: SessionDep):
    pcs = session.exec(select(Computer)).all()
    logs = session.exec(select(ActivityLog)).all()

    total_pcs = len(pcs)
    active_pcs = sum(1 for p in pcs if p.status == "Active")
    flagged_pcs = sum(1 for p in pcs if p.status == "Flagged")
    total_logs = len(logs)
    misuse_count = sum(1 for l in logs if l.is_misuse)
    focus_score = (
        round(((total_logs - misuse_count) / total_logs) * 100, 1)
        if total_logs > 0
        else 100.0
    )

    return {
        "total_pcs": total_pcs,
        "active_pcs": active_pcs,
        "flagged_pcs": flagged_pcs,
        "total_sessions": total_logs,
        "misuse_alerts": misuse_count,
        "lab_focus_score_percent": focus_score,
    }


@router.post("/rules", response_model=BlockedRule)
def add_blocked_rule(rule: BlockedRule, session: SessionDep):
    session.add(rule)
    session.commit()
    session.refresh(rule)
    return rule


@router.get("/rules", response_model=list[BlockedRule])
def list_blocked_rules(session: SessionDep):
    seed_default_rules(session)
    return session.exec(select(BlockedRule)).all()
