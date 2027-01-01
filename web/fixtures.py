import json
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient
from devlab.config import Settings
from devlab.main import create_app

with TemporaryDirectory() as directory:
    with TestClient(create_app(Settings(data_dir=Path(directory), allowed_hosts=("testserver",)))) as client:
        paths = ["/api/roadmap"] + ["/api/labs/" + lab["id"] for lab in client.get("/api/labs").json()]
        print(json.dumps([[path, client.get(path).text] for path in paths]))
