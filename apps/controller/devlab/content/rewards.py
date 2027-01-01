"""Points (XP), Ranks, Unlockable Badges, and Certificates computed from real progress."""
from __future__ import annotations

from dataclasses import asdict, dataclass

from .exams import EXAM_TRACKS
from ..engine.labs import Lab
from .linux_curriculum import LINUX_CHAPTERS
from .roadmap import TOPICS_BY_ID

DIFFICULTY_XP = {"beginner": 100, "intermediate": 150, "advanced": 250}
FIRST_TRY_BONUS = 25
ROADMAP_TOPIC_XP = 15
LINUX_CHAPTER_XP = 25
EXAM_OBJECTIVE_XP = 10

RANKS: tuple[tuple[int, int, str], ...] = (
    (1, 0, "Shell Apprentice"),
    (2, 150, "Linux Operator"),
    (3, 400, "Container Builder"),
    (4, 750, "Pipeline Engineer"),
    (5, 1200, "IaC Architect"),
    (6, 1800, "Kubernetes Specialist"),
    (7, 2500, "Principal SRE"),
)


@dataclass(frozen=True)
class Badge:
    id: str
    icon: str
    title: str
    description: str
    xp_hint: str
    unlocked: bool
    group: str = "Core DevOps & Linux Labs"


@dataclass(frozen=True)
class Certificate:
    id: str
    title: str
    subtitle: str
    requirement: str
    unlocked: bool
    progress_text: str


def lab_xp(lab: Lab) -> int:
    return DIFFICULTY_XP.get(lab.difficulty, 100)


def compute_rewards(labs: list[Lab], progress: dict[str, dict], topic_status: dict[str, str]) -> dict:
    completed_ids = {lid for lid, row in progress.items() if row.get("status") == "completed"}
    first_try_ids = {
        lid for lid, row in progress.items()
        if row.get("status") == "completed" and int(row.get("attempts", 0)) == 1
    }

    # 1. Calculate XP breakdown
    lab_points = 0
    bonus_points = 0
    lab_breakdown = []
    for lab in labs:
        base = lab_xp(lab)
        done = lab.id in completed_ids
        first_try = lab.id in first_try_ids
        earned = (base + (FIRST_TRY_BONUS if first_try else 0)) if done else 0
        lab_points += base if done else 0
        bonus_points += FIRST_TRY_BONUS if first_try else 0
        lab_breakdown.append({
            "id": lab.id,
            "title": lab.title,
            "stage": lab.stage,
            "difficulty": lab.difficulty,
            "base_xp": base,
            "earned_xp": earned,
            "completed": done,
            "first_try": first_try,
        })

    roadmap_done = sum(1 for tid in TOPICS_BY_ID if topic_status.get(tid) == "done")
    linux_done = sum(1 for ch in LINUX_CHAPTERS if topic_status.get(f"linux:{ch.id}") == "done")
    exam_obj_done = sum(
        1
        for tr in EXAM_TRACKS
        for gi, dom in enumerate(tr.domains)
        for ii in range(len(dom.objectives))
        if topic_status.get(f"examobj:{tr.id}:{gi}.{ii}") == "done"
    )
    topic_points = (
        roadmap_done * ROADMAP_TOPIC_XP
        + linux_done * LINUX_CHAPTER_XP
        + exam_obj_done * EXAM_OBJECTIVE_XP
    )
    total_xp = lab_points + bonus_points + topic_points

    # 2. Rank & progress to next level
    level, cur_floor, rank_title = RANKS[0]
    next_level = None
    for lvl, floor, title in RANKS:
        if total_xp >= floor:
            level, cur_floor, rank_title = lvl, floor, title
        else:
            next_level = {"level": lvl, "title": title, "xp_needed": floor, "xp_remaining": floor - total_xp}
            break
    if next_level:
        span = max(1, next_level["xp_needed"] - cur_floor)
        level_pct = min(100, round(100 * (total_xp - cur_floor) / span))
    else:
        level_pct = 100

    # 3. Unlockable Badges
    stage0_labs = [l.id for l in labs if l.stage == 0]
    stage0_done = sum(1 for lid in stage0_labs if lid in completed_ids)
    free_labs = [l.id for l in labs if l.tier == "community"]
    free_done = sum(1 for lid in free_labs if lid in completed_ids)

    badges = [
        Badge("first-lab", "🎯", "First Blood", "Complete your very first hands-on VM lab.", "+100 XP", len(completed_ids) >= 1, "Milestones"),
        Badge("first-try", "⚡", "First-Try Ace", "Pass any lab on the very first Check attempt.", f"+{FIRST_TRY_BONUS} XP bonus", len(first_try_ids) >= 1, "Milestones"),
        Badge("linux-admin", "🐧", "Linux Sysadmin", "Complete at least 2 Stage 0 Linux labs or 5 Linux Sysadmin chapters.", "Linux mastery", stage0_done >= 2 or linux_done >= 5, "Core DevOps & Linux Labs"),
        Badge("docker-tamer", "🐳", "Container Tamer", "Fix the broken Docker Compose stack.", "+100 XP", "compose-broken-app" in completed_ids, "Core DevOps & Linux Labs"),
        Badge("cicd-builder", "🚀", "CI/CD Automator", "Repair the Git-triggered CI/CD pipeline.", "+150 XP", "cicd-broken-pipeline" in completed_ids, "Core DevOps & Linux Labs"),
        Badge("iac-architect", "🏗️", "IaC Builder", "Provision and configure with OpenTofu & Ansible.", "+150 XP", "iac-opentofu-ansible" in completed_ids, "Core DevOps & Linux Labs"),
        Badge("k8s-navigator", "☸️", "K8s Navigator", "Troubleshoot and upgrade a Kubernetes Helm release.", "+150 XP", "k8s-helm-troubleshooting" in completed_ids, "Core DevOps & Linux Labs"),
        Badge("obs-pro", "📈", "Observability Pro", "Fix Prometheus scraping and alerting rules.", "+150 XP", "observability-prometheus-alerts" in completed_ids, "Core DevOps & Linux Labs"),
        Badge("sec-guardian", "🔒", "DevSecOps Guardian", "Harden a Docker container and remove hardcoded secrets.", "+150 XP", "devsecops-container-hardening" in completed_ids, "Core DevOps & Linux Labs"),
        Badge("sre-commander", "🚨", "Incident Commander", "Resolve a live SEV-1 outage and write a postmortem.", "+250 XP", "sre-incident-response" in completed_ids, "Core DevOps & Linux Labs"),
        Badge("capstone-grad", "🏆", "Capstone Graduate", "Deploy, monitor, and back up the Stage 10 Capstone stack.", "+250 XP", "capstone-full-stack-deploy" in completed_ids, "Milestones"),
        Badge("rhcsa-mock", "🎩", "RHCSA Mock Passer", "Pass the hands-on RHCSA (EX200) mock exam VM.", "+150 XP", "exam-rhcsa-mock" in completed_ids, "Certification Mock Exams"),
        Badge("rhce-mock", "⚙️", "RHCE Automation Pro", "Pass the hands-on RHCE (EX294) Ansible mock exam VM.", "+150 XP", "exam-rhce-mock" in completed_ids, "Certification Mock Exams"),
        Badge("cka-mock", "☸️", "CKA Cluster Ace", "Pass the hands-on CKA Kubernetes mock exam VM.", "+250 XP", "exam-cka-mock" in completed_ids, "Certification Mock Exams"),
    ]

    # 4. Printable Milestone Certificates
    certificates = [
        Certificate(
            id="linux-sysadmin",
            title="Linux System Administrator Certificate",
            subtitle="Foundations, Storage, Networking, Hardening & Troubleshooting",
            requirement="Complete all Stage 0 Linux labs or 10+ Linux Sysadmin chapters",
            unlocked=(len(stage0_labs) > 0 and stage0_done == len(stage0_labs)) or linux_done >= 10,
            progress_text=f"{stage0_done}/{len(stage0_labs)} Linux labs · {linux_done}/{len(LINUX_CHAPTERS)} chapters",
        ),
        Certificate(
            id="community-devops",
            title="DevOps Foundations Certificate",
            subtitle="Linux, Automation, Docker Compose & CI/CD Pipelines",
            requirement="Complete all Community track labs (Stages 0–3)",
            unlocked=len(free_labs) > 0 and free_done == len(free_labs),
            progress_text=f"{free_done}/{len(free_labs)} Community labs completed",
        ),
        Certificate(
            id="devops-master",
            title="Full-Stack DevOps Engineer Certificate",
            subtitle="Complete 11-Stage Local DevOps Curriculum & Capstone",
            requirement="Complete the Stage 10 Capstone lab and earn at least 1,000 XP",
            unlocked="capstone-full-stack-deploy" in completed_ids and total_xp >= 1000,
            progress_text=f"{total_xp}/1000 XP · Capstone {'done' if 'capstone-full-stack-deploy' in completed_ids else 'pending'}",
        ),
    ]

    return {
        "xp": total_xp,
        "lab_xp": lab_points,
        "bonus_xp": bonus_points,
        "topic_xp": topic_points,
        "level": level,
        "rank": rank_title,
        "level_pct": level_pct,
        "next_level": next_level,
        "completed_labs": len(completed_ids),
        "total_labs": len(labs),
        "badges": [asdict(b) for b in badges],
        "badges_unlocked": sum(1 for b in badges if b.unlocked),
        "certificates": [asdict(c) for c in certificates],
        "lab_breakdown": lab_breakdown,
    }
