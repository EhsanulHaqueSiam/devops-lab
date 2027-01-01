import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import uvicorn

controller = Path(__file__).resolve().parents[2] / "apps" / "controller"
sys.path[:0] = [str(controller), str(controller / "tests")]

from conftest import FakeRuntime
from devlab.engine.checks import CheckItem, CheckResult
from devlab.config import Settings
from devlab.main import create_app

with TemporaryDirectory() as folder:
    app = create_app(Settings(data_dir=Path(folder)), FakeRuntime())

    @app.post("/_test/compose-failure")
    def seed_failure():
        app.state.service.progress.record_check("compose-broken-app", CheckResult(False, [
            CheckItem("Port 8080 answers", True),
            CheckItem("nginx reaches the API", False, "nginx returned 502"),
        ]))

    uvicorn.run(app, host="127.0.0.1", port=18923, log_level="error")
