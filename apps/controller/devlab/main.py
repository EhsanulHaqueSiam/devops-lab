from __future__ import annotations

from pathlib import Path
from urllib.parse import parse_qs

import yaml
from fastapi import FastAPI, HTTPException, Request, WebSocket
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from markdown_it import MarkdownIt
from starlette.concurrency import run_in_threadpool

from . import __version__
from .config import Settings
from .content.diagrams import DIAGRAMS
from .content.exams import EXAM_TRACKS, EXAMS_BY_ID
from .content.linux_commands import CMD_CATEGORIES, LINUX_COMMANDS
from .content.linux_curriculum import LINUX_BY_ID, LINUX_CHAPTERS, LINUX_PHASES
from .content.rewards import FIRST_TRY_BONUS, compute_rewards, lab_xp
from .content.roadmap import ROADMAP, TOPICS_BY_ID
from .db import VALID_TOPIC_STATUSES, LearnerProgress, ProgressStore
from .engine.checks import CheckResult, parse_check_output
from .engine.jobs import JobManager, LabBusyError, LogFn
from .engine.labs import STAGES, Lab, LabCatalog
from .engine.preflight import run_preflight
from .engine.runtime import NOT_CREATED, RUNNING, Runtime, VagrantRuntime
from .engine.terminal import bridge
from .engine.tools import DEVOPS_TOOLS, TOOLS_BY_ID, BrowserProxyManager, ToolManager
from .engine.vscode import VSCodeManager
from .origin_guard import OriginGuard

HERE = Path(__file__).resolve().parent
ACTIONS = ("start", "stop", "reset", "destroy")
STATUS_EVENT = "lab-status-changed"

VENDOR = {
    "motion": ("motion.js", "https://cdn.jsdelivr.net/npm/motion@15.1.0/dist/motion.js"),
    "htmx": ("htmx.min.js", "https://cdn.jsdelivr.net/npm/htmx.org@2.0.4/dist/htmx.min.js"),
    "xterm_js": ("xterm.js", "https://cdn.jsdelivr.net/npm/@xterm/xterm@5.5.0/lib/xterm.js"),
    "xterm_css": ("xterm.css", "https://cdn.jsdelivr.net/npm/@xterm/xterm@5.5.0/css/xterm.css"),
    "xterm_fit": ("addon-fit.js", "https://cdn.jsdelivr.net/npm/@xterm/addon-fit@0.10.0/lib/addon-fit.js"),
}


class LabService:
    def __init__(self, settings: Settings, runtime: Runtime):
        self.settings = settings
        self.catalog = LabCatalog(settings.labs_dir)
        self.runtime = runtime
        self.jobs = JobManager()
        self.progress = ProgressStore(settings.db_path)
        self.vscode = VSCodeManager(runtime)
        self.tools = ToolManager(runtime)
        self.browser = BrowserProxyManager(runtime)

    def get_lab(self, lab_id: str) -> Lab:
        lab = self.catalog.get(lab_id)
        if lab is None:
            raise HTTPException(status_code=404, detail=f"unknown lab '{lab_id}'")
        return lab

    def running_other_labs(self, lab: Lab) -> list[str]:
        return [
            other.id
            for other in self.catalog.labs.values()
            if other.id != lab.id and self.runtime.state(other) == RUNNING
        ]

    def status(self, lab: Lab) -> dict:
        state = self.runtime.state(lab)
        busy = self.jobs.is_busy(lab.id)
        job = self.jobs.latest(lab.id)
        idle = not busy
        other_running = self.running_other_labs(lab) if state != RUNNING else []
        return {
            "lab_id": lab.id,
            "state": state,
            "busy": busy,
            "other_running": other_running,
            "job": job.to_dict(tail=0) if job else None,
            "can": {
                "start": idle and state != RUNNING,
                "stop": idle and state == RUNNING,
                "reset": idle and state != NOT_CREATED,
                "destroy": idle and state != NOT_CREATED,
                "check": idle and state == RUNNING,
                "terminal": idle and state == RUNNING,
            },
        }

    def submit(self, lab: Lab, action: str, learner: LearnerProgress):
        if action not in ACTIONS:
            raise HTTPException(status_code=400, detail=f"unknown action '{action}'")
        fn = getattr(self.runtime, action)

        def run(log: LogFn) -> None:
            if action in ("stop", "reset", "destroy"):
                self.vscode.stop(lab.id)
                self.browser.close_lab(lab.id)
            fn(lab, log)
            if action == "start":
                learner.mark_started(lab.id)

        try:
            return self.jobs.submit(lab.id, action, run)
        except LabBusyError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    def run_check(self, lab: Lab, learner: LearnerProgress) -> tuple[CheckResult, int | None]:
        if self.jobs.is_busy(lab.id):
            return CheckResult.failure("wait for the current operation to finish"), None
        if self.runtime.state(lab) != RUNNING:
            return CheckResult.failure("the lab VM is not running; press Start first"), None
        remote = f"/tmp/devlab-check-{lab.id}.sh"
        try:
            # Windows checkouts may have CRLF line endings, which bash rejects.
            script = lab.check_path.read_bytes().replace(b"\r\n", b"\n")
            res = self.runtime.exec(
                lab, f"sudo bash {remote}; rc=$?; rm -f {remote}; exit $rc",
                timeout=lab.check_timeout, upload={remote: script})
        except Exception as exc:
            return CheckResult.failure(f"could not run the checker: {exc}"), None
        if res.exit_code != 0:
            output = f"{res.stdout}\n{res.stderr}".strip()
            return CheckResult.failure(f"checker exited with code {res.exit_code}", output), None
        result = parse_check_output(res.stdout)
        if result.error and res.stderr:
            result.output = f"{result.output}\n{res.stderr}".strip()
        return result, learner.record_check(lab.id, result)


def create_app(settings: Settings | None = None, runtime: Runtime | None = None) -> FastAPI:
    settings = settings or Settings()
    runtime = runtime or VagrantRuntime(settings.vagrant_bin, settings.clean_snapshot)
    service = LabService(settings, runtime)

    app = FastAPI(title="DevOps Lab", version=__version__)
    app.state.service = service
    app.add_middleware(OriginGuard, allowed_hosts=settings.allowed_hosts)
    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")

    templates = Jinja2Templates(directory=HERE / "templates")
    markdown = MarkdownIt("commonmark", {"html": False}).enable("table")

    def asset(name: str) -> str:
        filename, cdn = VENDOR[name]
        return f"/static/vendor/{filename}" if (HERE / "static" / "vendor" / filename).is_file() else cdn

    def static_url(filename: str) -> str:
        path = HERE / "static" / filename
        ver = int(path.stat().st_mtime) if path.is_file() else 0
        return f"/static/{filename}?v={ver}"

    def guide_body(lab: Lab) -> str:
        source = lab.guide_path.read_text(encoding="utf-8")
        if source.startswith("# "):
            source = source.partition("\n")[2]
        return markdown.render(source)

    templates.env.globals.update(asset=asset, static_url=static_url, inline_md=markdown.renderInline,
                                 version=__version__, stages=STAGES, diagrams=DIAGRAMS)

    SESSION_COOKIE = "devlab_session"

    def learner(request: Request) -> LearnerProgress:
        if not hasattr(request.state, "learner"):
            request.state.learner = service.progress.for_session(request.cookies.get(SESSION_COOKIE))
        return request.state.learner

    async def read_form(request: Request) -> dict[str, str]:
        raw = (await request.body()).decode("utf-8", "replace")
        parsed = parse_qs(raw, keep_blank_values=True)
        return {key: values[0] for key, values in parsed.items()}

    def render(request: Request, name: str, trigger: bool = False, active_nav: str = "", **context) -> HTMLResponse:
        if active_nav:
            profile = learner(request)
            context.update(current_user=profile.user, active_nav=active_nav)
            if "all_progress" not in context:
                context["all_progress"] = profile.all()
            history = context["all_progress"]
            if "rewards" not in context:
                topics = context["topic_status"] if "topic_status" in context else profile.all_topics()
                context["rewards"] = compute_rewards(service.catalog.ordered(), history, topics)
            if active_nav not in ("lab", "linux", "exams", "auth"):
                suggested = context["next_lab"] if "next_lab" in context else recommended_lab(history)
                context.update(
                    suggested=suggested,
                    installed_labs=service.catalog.labs,
                    resuming=suggested is not None and history.get(suggested.id, {}).get("status") == "in_progress",
                )
        response = templates.TemplateResponse(request, name, context)
        if trigger:
            response.headers["HX-Trigger"] = STATUS_EVENT
        return response

    def recommended_lab(progress: dict) -> Lab | None:
        labs = service.catalog.ordered()
        active = [lab for lab in labs if progress.get(lab.id, {}).get("status") == "in_progress"]
        if active:
            return max(active, key=lambda lab: progress[lab.id]["updated_at"])
        exams = {exam.lab_id for exam in EXAM_TRACKS}
        remaining = (lab for lab in labs if progress.get(lab.id, {}).get("status") != "completed")
        return min(remaining, key=lambda lab: lab.id in exams, default=None)

    def roadmap_summary(request: Request) -> dict:
        progress = learner(request).all()
        topic_status = learner(request).all_topics()
        by_stage = service.catalog.by_stage()
        stage_completed = {
            stage: sum(progress.get(lab.id, {}).get("status") == "completed" for lab in labs)
            for stage, labs in by_stage.items()
        }
        topics_total = len(TOPICS_BY_ID)
        topics_done = sum(1 for tid in TOPICS_BY_ID if topic_status.get(tid) == "done")
        return {
            "roadmap": ROADMAP,
            "has_practice": service.catalog.get("compose-broken-app") is not None,
            "next_lab": recommended_lab(progress),
            "by_stage": by_stage,
            "all_progress": progress,
            "topic_status": topic_status,
            "stage_completed": stage_completed,
            "total": len(service.catalog.labs),
            "completed": sum(stage_completed.values()),
            "topics_total": topics_total,
            "topics_done": topics_done,
        }

    @app.get("/home", response_class=HTMLResponse)
    def home_page(request: Request):
        ordered = service.catalog.ordered()
        return render(
            request,
            "home.html",
            featured_labs=[lab for lab in ordered if lab.order == 1][:3],
            active_nav="home",
        )

    @app.get("/", response_class=HTMLResponse)
    def index(request: Request):
        summary = roadmap_summary(request)
        featured = [labs[0] for labs in summary["by_stage"].values() if labs][:4]
        return render(request, "index.html", errors=service.catalog.errors,
                      featured_labs=featured, **summary, active_nav="road")

    @app.get("/topics/{topic_id}", response_class=HTMLResponse)
    def topic_drawer(request: Request, topic_id: str):
        topic = TOPICS_BY_ID.get(topic_id)
        if topic is None:
            raise HTTPException(status_code=404, detail=f"unknown topic '{topic_id}'")
        return render(
            request,
            "partials/topic_drawer.html",
            topic=topic,
            status=learner(request).get_topic(topic.id),
            labs=service.catalog.by_stage()[topic.stage],
            progress=learner(request).all(),
        )

    @app.post("/topics/{topic_id}/status/{status}", response_class=HTMLResponse)
    def update_topic_status(request: Request, topic_id: str, status: str):
        topic = TOPICS_BY_ID.get(topic_id)
        if topic is None:
            raise HTTPException(status_code=404, detail=f"unknown topic '{topic_id}'")
        if status not in VALID_TOPIC_STATUSES:
            raise HTTPException(status_code=400, detail=f"invalid status '{status}'")
        learner(request).set_topic(topic.id, status)
        topics = learner(request).all_topics()
        return render(
            request,
            "partials/topic_drawer.html",
            topic=topic,
            status=status,
            labs=service.catalog.by_stage()[topic.stage],
            progress=learner(request).all(),
            oob=True,
            topics_done=sum(topics.get(tid) == "done" for tid in TOPICS_BY_ID),
            topics_total=len(TOPICS_BY_ID),
        )

    @app.get("/labs", response_class=HTMLResponse)
    def lab_catalog(request: Request, q: str = "", stage: str = "", status: str = "", preview: str = ""):
        labels = {"completed": "Passed", "in_progress": "In progress", "not_started": "Not started"}
        if status and status not in labels:
            raise HTTPException(status_code=400, detail="unknown progress filter")
        if stage and (not stage.isdecimal() or len(stage) > 2 or int(stage) not in STAGES):
            raise HTTPException(status_code=400, detail="unknown stage")
        stage_id = int(stage) if stage else None
        labs = service.catalog.ordered()
        progress = learner(request).all()
        if status:
            labs = [lab for lab in labs if progress.get(lab.id, {}).get("status", "not_started") == status]
        if stage_id is not None:
            labs = [lab for lab in labs if lab.stage == stage_id]
        query = q.strip().casefold()
        if query:
            labs = [lab for lab in labs if query in " ".join((lab.title, lab.summary, lab.id, *lab.tags)).casefold()]
        return render(request, "catalog.html", active_nav="catalog", labs=labs, q=q, stage=stage_id,
                      all_progress=progress, labels=labels, status=status, preview=preview,
                      enhanced=(HERE / "static/dist/catalog.js").is_file())

    def compose_practice(lab: Lab) -> dict[str, str] | None:
        if lab.id != "compose-broken-app":
            return None
        source = lab.path / "files/app/docker-compose.yml"
        try:
            services = yaml.safe_load(source.read_text(encoding="utf-8"))["services"]
            env = services["api"]["environment"]
            return {"ports": services["web"]["ports"][0], "bind": env["BIND_ADDR"], "redis": env["REDIS_HOST"]}
        except (OSError, yaml.YAMLError, KeyError, IndexError, TypeError):
            return None

    @app.get("/labs/{lab_id}/preview", response_class=HTMLResponse)
    def lab_preview(request: Request, lab_id: str):
        lab = service.get_lab(lab_id)
        return render(request, "preview.html", lab=lab, progress=learner(request).get(lab_id),
                      practice=compose_practice(lab), active_nav="preview")

    @app.get("/labs/{lab_id}", response_class=HTMLResponse)
    def lab_page(request: Request, lab_id: str):
        lab = service.get_lab(lab_id)
        prev_lab, next_lab = service.catalog.neighbors(lab.id)
        history = learner(request).all()
        return render(
            request,
            "lab.html",
            lab=lab,
            guide=guide_body(lab),
            practice=compose_practice(lab),
            progress=history.get(lab.id, {}),
            all_progress=history,
            ordered_labs=service.catalog.ordered(),
            prev_lab=prev_lab,
            next_lab=next_lab,
            active_nav="lab",
        )

    def _linux_context(request: Request, chapter_id: str) -> dict:
        chapter = LINUX_BY_ID.get(chapter_id)
        if chapter is None:
            raise HTTPException(status_code=404, detail=f"unknown linux chapter '{chapter_id}'")
        topic_status = learner(request).all_topics()
        statuses = {c.id: topic_status.get(f"linux:{c.id}", "todo") for c in LINUX_CHAPTERS}
        done_count = sum(st == "done" for st in statuses.values())
        idx = LINUX_CHAPTERS.index(chapter)
        prev_ch = LINUX_CHAPTERS[idx - 1] if idx > 0 else None
        next_ch = LINUX_CHAPTERS[idx + 1] if idx + 1 < len(LINUX_CHAPTERS) else None
        linked_lab = service.get_lab(chapter.lab_id)
        return {
            "phases": LINUX_PHASES,
            "chapters": LINUX_CHAPTERS,
            "chapter": chapter,
            "statuses": statuses,
            "status": statuses[chapter.id],
            "done_count": done_count,
            "total_chapters": len(LINUX_CHAPTERS),
            "prev_chapter": prev_ch,
            "next_chapter": next_ch,
            "lab": linked_lab,
            "guide": guide_body(linked_lab),
            "progress": learner(request).get(linked_lab.id),
            "topic_status": topic_status,
            "cmd_categories": CMD_CATEGORIES,
            "linux_commands": LINUX_COMMANDS,
        }

    @app.get("/roadmaps/linux", response_class=HTMLResponse)
    def linux_roadmap_page(request: Request):
        topic_status = learner(request).all_topics()
        statuses = {c.id: topic_status.get(f"linux:{c.id}", "todo") for c in LINUX_CHAPTERS}
        done_count = sum(st == "done" for st in statuses.values())
        return render(
            request,
            "linux_roadmap.html",
            phases=LINUX_PHASES,
            chapters=LINUX_CHAPTERS,
            statuses=statuses,
            topic_status=topic_status,
            done_count=done_count,
            total_chapters=len(LINUX_CHAPTERS),
            active_nav="linux_road",
        )

    @app.get("/linux", response_class=HTMLResponse)
    def linux_index(request: Request):
        return linux_chapter(request, LINUX_CHAPTERS[0].id)

    @app.get("/linux/{chapter_id}", response_class=HTMLResponse)
    def linux_chapter(request: Request, chapter_id: str):
        return render(request, "linux.html", **_linux_context(request, chapter_id), active_nav="linux")

    @app.post("/linux/{chapter_id}/status/{status}", response_class=HTMLResponse)
    def linux_chapter_status(request: Request, chapter_id: str, status: str):
        if chapter_id not in LINUX_BY_ID:
            raise HTTPException(status_code=404, detail=f"unknown linux chapter '{chapter_id}'")
        if status not in VALID_TOPIC_STATUSES:
            raise HTTPException(status_code=400, detail=f"invalid status '{status}'")
        learner(request).set_topic(f"linux:{chapter_id}", status)
        return linux_chapter(request, chapter_id)

    @app.get("/signup", response_class=HTMLResponse)
    def signup_page(request: Request):
        if learner(request).user:
            return RedirectResponse(url="/account", status_code=303)
        return render(request, "signup.html", error="", form={}, active_nav="auth")

    @app.post("/signup", response_class=HTMLResponse)
    async def signup_submit(request: Request):
        form = await read_form(request)
        name, email = form.get("name", "").strip(), form.get("email", "").strip()
        password, confirm = form.get("password", ""), form.get("confirm", "")
        if password != confirm:
            return render(request, "signup.html", error="Passwords do not match.",
                          form={"name": name, "email": email}, active_nav="auth")
        try:
            user = service.progress.create_user(email, name, password)
        except ValueError as exc:
            return render(request, "signup.html", error=str(exc),
                          form={"name": name, "email": email}, active_nav="auth")
        token = service.progress.create_session(user["id"])
        resp = RedirectResponse(url="/rewards", status_code=303)
        resp.set_cookie(SESSION_COOKIE, token, httponly=True, samesite="lax", max_age=30 * 86400)
        return resp

    @app.get("/login", response_class=HTMLResponse)
    def login_page(request: Request):
        if learner(request).user:
            return RedirectResponse(url="/account", status_code=303)
        return render(request, "login.html", error="", email="", active_nav="auth")

    @app.post("/login", response_class=HTMLResponse)
    async def login_submit(request: Request):
        form = await read_form(request)
        email, password = form.get("email", "").strip(), form.get("password", "")
        user = service.progress.authenticate(email, password)
        if user is None:
            return render(request, "login.html", error="Invalid email or password.",
                          email=email, active_nav="auth")
        token = service.progress.create_session(user["id"])
        resp = RedirectResponse(url="/", status_code=303)
        resp.set_cookie(SESSION_COOKIE, token, httponly=True, samesite="lax", max_age=30 * 86400)
        return resp

    @app.post("/logout")
    def logout_submit(request: Request):
        service.progress.delete_session(request.cookies.get(SESSION_COOKIE))
        resp = RedirectResponse(url="/home", status_code=303)
        resp.delete_cookie(SESSION_COOKIE)
        return resp

    def exam_progress(topics: dict[str, str], history: dict) -> dict:
        return {
            exam.id: {
                "objectives": exam.completed_objectives(topics),
                "domains": {d.id for d in exam.domains if topics.get(f"exam:{exam.id}:{d.id}") == "done"},
                "lab_status": history.get(exam.lab_id, {}).get("status", "not_started"),
            }
            for exam in EXAM_TRACKS
        }

    @app.get("/account", response_class=HTMLResponse)
    def account_page(request: Request):
        profile = learner(request)
        if profile.user is None:
            return RedirectResponse(url="/login", status_code=303)
        topic_status = profile.all_topics()
        all_progress = profile.all()
        linux_done = sum(1 for ch in LINUX_CHAPTERS if topic_status.get(f"linux:{ch.id}") == "done")
        topics_done = sum(1 for tid in TOPICS_BY_ID if topic_status.get(tid) == "done")
        tracks = exam_progress(topic_status, all_progress)
        return render(
            request,
            "account.html",
            user=profile.user,
            role=profile.get_setting("role", "DevOps & Linux Engineer"),
            bio=profile.get_setting("bio", "Learning DevOps hands-on with local VirtualBox labs."),
            linux_done=linux_done,
            linux_total=len(LINUX_CHAPTERS),
            topics_done=topics_done,
            topics_total=len(TOPICS_BY_ID),
            exams=EXAM_TRACKS,
            track_progress=tracks,
            exams_passed=sum(t["lab_status"] == "completed" for t in tracks.values()),
            all_progress=all_progress,
            topic_status=topic_status,
            active_nav="auth",
        )

    @app.post("/account/profile")
    async def account_update_profile(request: Request):
        profile = learner(request)
        if profile.user is None:
            return RedirectResponse(url="/login", status_code=303)
        form = await read_form(request)
        role = form.get("role", "").strip()[:60] or "DevOps & Linux Engineer"
        bio = form.get("bio", "").strip()[:180]
        profile.set_setting("role", role)
        profile.set_setting("bio", bio)
        return RedirectResponse(url="/account", status_code=303)

    def _exam_context(request: Request, exam_id: str) -> dict:
        exam = EXAMS_BY_ID.get(exam_id)
        if exam is None:
            raise HTTPException(status_code=404, detail=f"unknown exam '{exam_id}'")
        profile = learner(request)
        topic_status = profile.all_topics()
        all_progress = profile.all()
        tracks = exam_progress(topic_status, all_progress)
        lab = service.get_lab(exam.lab_id)
        return {
            "exams": EXAM_TRACKS,
            "exam": exam,
            "track_progress": tracks,
            "obj_done": tracks[exam.id]["objectives"],
            "lab": lab,
            "progress": all_progress.get(lab.id, {}),
            "related_labs": [item for lid in exam.related_labs if (item := service.catalog.get(lid))],
            "all_progress": all_progress,
            "topic_status": topic_status,
        }

    @app.get("/certifications", response_class=HTMLResponse)
    def certifications_index(request: Request):
        return certifications_page(request, EXAM_TRACKS[0].id)

    @app.get("/certifications/{exam_id}", response_class=HTMLResponse)
    def certifications_page(request: Request, exam_id: str):
        return render(request, "certifications.html", **_exam_context(request, exam_id), active_nav="certs")

    @app.get("/exams", response_class=HTMLResponse)
    def exams_index(request: Request):
        return exam_page(request, EXAM_TRACKS[0].id)

    @app.get("/exams/{exam_id}", response_class=HTMLResponse)
    def exam_page(request: Request, exam_id: str):
        context = _exam_context(request, exam_id)
        return render(request, "exams.html", guide=guide_body(context["lab"]), **context, active_nav="exams")

    @app.post("/exams/{exam_id}/objectives/{group_idx}/{item_idx}", response_class=HTMLResponse)
    def exam_objective_toggle(request: Request, exam_id: str, group_idx: int, item_idx: int):
        exam = EXAMS_BY_ID.get(exam_id)
        if exam is None or not (0 <= group_idx < len(exam.domains)):
            raise HTTPException(status_code=404, detail="unknown exam or domain")
        dom = exam.domains[group_idx]
        if not (0 <= item_idx < len(dom.objectives)):
            raise HTTPException(status_code=404, detail="unknown objective")
        key = f"examobj:{exam_id}:{group_idx}.{item_idx}"
        profile = learner(request)
        profile.set_topic(key, "todo" if profile.get_topic(key) == "done" else "done")
        done = exam.completed_objectives(profile.all_topics())
        all_checked = all(f"{group_idx}.{i}" in done for i in range(len(dom.objectives)))
        profile.set_topic(f"exam:{exam_id}:{dom.id}", "done" if all_checked else "todo")
        return render(request, "partials/exam_checklist.html", oob=True, exam=exam, obj_done=done)

    @app.post("/exams/{exam_id}/domains/{domain_id}/status/{status}", response_class=HTMLResponse)
    def exam_domain_status(request: Request, exam_id: str, domain_id: str, status: str):
        exam = EXAMS_BY_ID.get(exam_id)
        if exam is None or not any(d.id == domain_id for d in exam.domains):
            raise HTTPException(status_code=404, detail="unknown exam or domain")
        if status not in VALID_TOPIC_STATUSES:
            raise HTTPException(status_code=400, detail=f"invalid status '{status}'")
        learner(request).set_topic(f"exam:{exam_id}:{domain_id}", status)
        return exam_page(request, exam_id)

    def _learner_cert_name(request: Request) -> str:
        profile = learner(request)
        if profile.user is None:
            return "DevOps Learner"
        return profile.get_setting("cert_name", profile.user["name"])

    @app.get("/rewards", response_class=HTMLResponse)
    def rewards_page(request: Request):
        return render(
            request,
            "rewards.html",
            learner_name=_learner_cert_name(request),
            active_nav="rewards",
        )

    @app.post("/rewards/profile")
    async def rewards_set_name(request: Request):
        user = learner(request).user
        if user is None:
            return RedirectResponse(url="/login", status_code=303)
        form = await read_form(request)
        cleaned = form.get("name", "").strip()[:80] or user["name"]
        learner(request).set_setting("cert_name", cleaned)
        return RedirectResponse(url="/rewards", status_code=303)

    @app.get("/rewards/certificate/{cert_id}", response_class=HTMLResponse)
    def certificate_page(request: Request, cert_id: str):
        profile = learner(request)
        history = profile.all()
        rewards = compute_rewards(service.catalog.ordered(), history, profile.all_topics())
        cert = next((c for c in rewards["certificates"] if c["id"] == cert_id), None)
        if cert is None:
            raise HTTPException(status_code=404, detail=f"unknown certificate '{cert_id}'")
        return render(
            request,
            "certificate.html",
            cert=cert,
            all_progress=history,
            rewards=rewards,
            learner_name=_learner_cert_name(request),
            active_nav="rewards",
        )

    @app.get("/preflight", response_class=HTMLResponse)
    def preflight_page(request: Request):
        return render(request, "preflight.html", active_nav="preflight")

    @app.get("/labs/{lab_id}/status", response_class=HTMLResponse)
    def status_partial(request: Request, lab_id: str):
        lab = service.get_lab(lab_id)
        return render(request, "partials/status.html", lab=lab, status=service.status(lab))

    @app.post("/labs/{lab_id}/actions/{action}", response_class=HTMLResponse)
    def action_partial(request: Request, lab_id: str, action: str):
        lab = service.get_lab(lab_id)
        job = service.submit(lab, action, learner(request))
        return render(request, "partials/job.html", trigger=True, lab=lab, job=job)

    @app.get("/labs/{lab_id}/job", response_class=HTMLResponse)
    def job_partial(request: Request, lab_id: str):
        lab = service.get_lab(lab_id)
        job = service.jobs.latest(lab.id)
        return render(request, "partials/job.html", trigger=bool(job and job.done), lab=lab, job=job)

    @app.post("/labs/{lab_id}/check", response_class=HTMLResponse)
    async def check_partial(request: Request, lab_id: str):
        lab = service.get_lab(lab_id)
        result, completion = await run_in_threadpool(service.run_check, lab, learner(request))
        return render(
            request,
            "partials/check.html",
            lab=lab,
            result=result,
            earned_xp=lab_xp(lab) if completion else 0,
            first_try_bonus=FIRST_TRY_BONUS if completion == 1 else 0,
        )

    @app.get("/labs/{lab_id}/vscode", response_class=HTMLResponse)
    def vscode_partial(request: Request, lab_id: str):
        lab = service.get_lab(lab_id)
        vm_running = service.runtime.state(lab) == RUNNING
        return render(request, "partials/vscode.html", lab=lab, vm_running=vm_running,
                      session=service.vscode.status(lab))

    @app.post("/labs/{lab_id}/vscode/start", response_class=HTMLResponse)
    def vscode_start(request: Request, lab_id: str):
        lab = service.get_lab(lab_id)
        session = service.vscode.start(lab)
        vm_running = service.runtime.state(lab) == RUNNING
        return render(request, "partials/vscode.html", lab=lab, vm_running=vm_running, session=session)

    @app.post("/labs/{lab_id}/vscode/stop", response_class=HTMLResponse)
    def vscode_stop(request: Request, lab_id: str):
        lab = service.get_lab(lab_id)
        session = service.vscode.stop(lab.id)
        vm_running = service.runtime.state(lab) == RUNNING
        return render(request, "partials/vscode.html", lab=lab, vm_running=vm_running, session=session)

    def _tools_context(lab: Lab) -> dict:
        states = service.tools.states_for(lab.id)
        return {
            "lab": lab,
            "vm_running": service.runtime.state(lab) == RUNNING,
            "tools": DEVOPS_TOOLS,
            "states": states,
            "any_installing": any(s.status == "installing" for s in states.values()),
        }

    @app.get("/labs/{lab_id}/tools", response_class=HTMLResponse)
    def tools_partial(request: Request, lab_id: str):
        return render(request, "partials/tools.html", **_tools_context(service.get_lab(lab_id)))

    @app.post("/labs/{lab_id}/tools/{tool_id}/install", response_class=HTMLResponse)
    def tools_install(request: Request, lab_id: str, tool_id: str):
        lab = service.get_lab(lab_id)
        tool = TOOLS_BY_ID.get(tool_id)
        if tool is None:
            raise HTTPException(status_code=404, detail=f"unknown tool '{tool_id}'")
        service.tools.install(lab, tool)
        return render(request, "partials/tools.html", **_tools_context(lab))

    def _browser_presets(lab: Lab) -> list[dict]:
        presets: list[dict] = []
        seen: set[int] = set()
        for fp in lab.forwarded_ports:
            presets.append({"label": f"Lab :{fp['guest']}", "port": fp["guest"], "path": "/"})
            seen.add(fp["guest"])
        for t in DEVOPS_TOOLS:
            if t.web_port and t.web_port not in seen:
                presets.append({"label": f"{t.name.split(' ')[0]} :{t.web_port}", "port": t.web_port, "path": t.web_path})
                seen.add(t.web_port)
        return presets

    @app.get("/labs/{lab_id}/browser", response_class=HTMLResponse)
    def browser_partial(request: Request, lab_id: str):
        lab = service.get_lab(lab_id)
        return render(
            request,
            "partials/browser.html",
            lab=lab,
            vm_running=service.runtime.state(lab) == RUNNING,
            preview=service.browser.current(lab.id),
            presets=_browser_presets(lab),
        )

    @app.post("/labs/{lab_id}/browser/open", response_class=HTMLResponse)
    async def browser_open(request: Request, lab_id: str):
        lab = service.get_lab(lab_id)
        form = await read_form(request)
        path = form.get("path", "/")
        try:
            port = int(form.get("port", "8080"))
        except ValueError as exc:
            raise HTTPException(status_code=422, detail="port must be a number") from exc
        preview = await run_in_threadpool(service.browser.open_port, lab, port, path)
        return render(
            request,
            "partials/browser.html",
            lab=lab,
            vm_running=service.runtime.state(lab) == RUNNING,
            preview=preview,
            presets=_browser_presets(lab),
        )

    @app.get("/preflight/results", response_class=HTMLResponse)
    async def preflight_partial(request: Request):
        report = await run_in_threadpool(run_preflight, settings.data_dir, settings.vagrant_bin)
        return render(request, "partials/preflight_items.html", report=report,
                      has_practice=service.catalog.get("compose-broken-app") is not None)

    @app.websocket("/ws/labs/{lab_id}/terminal")
    async def terminal(ws: WebSocket, lab_id: str, cols: int = 100, rows: int = 30):
        lab = service.catalog.get(lab_id)
        if lab is None:
            await ws.close(code=4404)
            return
        await bridge(ws, lab, service.runtime, cols=cols, rows=rows)

    @app.get("/api/health")
    def api_health():
        return {"status": "ok", "version": __version__, "labs": len(service.catalog.labs),
                "lab_errors": service.catalog.errors}

    @app.get("/api/roadmap")
    def api_roadmap(request: Request):
        summary = roadmap_summary(request)
        return {
            "next_lab_id": summary["next_lab"].id if summary["next_lab"] else None,
            "labs_completed": summary["completed"],
            "labs_total": summary["total"],
            "topics_done": summary["topics_done"],
            "topics_total": summary["topics_total"],
            "stages": [
                {
                    "stage": node.stage,
                    "title": node.title,
                    "subtitle": node.subtitle,
                    "topics": [
                        {**t.to_dict(), "status": summary["topic_status"].get(t.id, "todo")}
                        for t in node.topics
                    ],
                    "labs": [
                        {**lab.to_dict(), "progress": summary["all_progress"].get(lab.id, {}).get("status", "not_started")}
                        for lab in summary["by_stage"].get(node.stage, [])
                    ],
                }
                for node in ROADMAP
            ],
        }

    @app.get("/api/linux")
    def api_linux(request: Request):
        topic_status = learner(request).all_topics()
        return {
            "total": len(LINUX_CHAPTERS),
            "done": sum(1 for c in LINUX_CHAPTERS if topic_status.get(f"linux:{c.id}") == "done"),
            "chapters": [
                {**c.to_dict(), "status": topic_status.get(f"linux:{c.id}", "todo")}
                for c in LINUX_CHAPTERS
            ],
        }

    @app.get("/api/linux/commands")
    def api_linux_commands():
        return {
            "total": len(LINUX_COMMANDS),
            "categories": list(CMD_CATEGORIES),
            "commands": [c.to_dict() for c in LINUX_COMMANDS],
        }

    @app.get("/api/labs")
    def api_labs(request: Request):
        progress = learner(request).all()
        return [{**lab.to_dict(), "progress": progress.get(lab.id, {}).get("status", "not_started")}
                for lab in service.catalog.labs.values()]

    @app.get("/api/labs/{lab_id}")
    def api_lab(request: Request, lab_id: str):
        lab = service.get_lab(lab_id)
        row = learner(request).get(lab.id)
        return {
            **lab.to_dict(),
            "guide": lab.guide_path.read_text(encoding="utf-8"),
            "hints": lab.hints,
            "forwarded_ports": lab.forwarded_ports,
            "progress": row["status"],
            "attempts": row["attempts"],
            "last_result": row["last_result"],
        }

    @app.get("/api/labs/{lab_id}/status")
    def api_status(lab_id: str):
        return service.status(service.get_lab(lab_id))

    @app.post("/api/labs/{lab_id}/actions/{action}")
    def api_action(request: Request, lab_id: str, action: str):
        job = service.submit(service.get_lab(lab_id), action, learner(request))
        return JSONResponse(job.to_dict(), status_code=202)

    @app.get("/api/labs/{lab_id}/job")
    def api_job(lab_id: str):
        job = service.jobs.latest(service.get_lab(lab_id).id)
        if job is None:
            raise HTTPException(status_code=404, detail="no job for this lab yet")
        return job.to_dict()

    @app.post("/api/labs/{lab_id}/check")
    async def api_check(request: Request, lab_id: str):
        result, _ = await run_in_threadpool(service.run_check, service.get_lab(lab_id), learner(request))
        return result.to_dict()

    @app.get("/api/labs/{lab_id}/vscode")
    def api_vscode(lab_id: str):
        return service.vscode.status(service.get_lab(lab_id)).to_dict()

    @app.get("/api/tools")
    def api_tools():
        return [t.to_dict() for t in DEVOPS_TOOLS]

    @app.get("/api/rewards")
    def api_rewards(request: Request):
        profile = learner(request)
        return compute_rewards(service.catalog.ordered(), profile.all(), profile.all_topics())

    @app.get("/api/exams")
    def api_exams(request: Request):
        topic_status = learner(request).all_topics()
        all_progress = learner(request).all()
        return [
            {
                **tr.to_dict(),
                "lab_completed": all_progress.get(tr.lab_id, {}).get("status") == "completed",
                "domains_done": sum(1 for d in tr.domains if topic_status.get(f"exam:{tr.id}:{d.id}") == "done"),
            }
            for tr in EXAM_TRACKS
        ]

    @app.get("/api/me")
    def api_me(request: Request):
        user = learner(request).user
        return {"authenticated": user is not None, "user": user}

    @app.get("/api/preflight")
    async def api_preflight():
        return await run_in_threadpool(run_preflight, settings.data_dir, settings.vagrant_bin)

    return app
