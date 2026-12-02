"""Peep's cloud: one small web app that answers every endpoint (see README.md)."""
from peep_cloud import ops
from peep_cloud.web import make_wsgi

app = make_wsgi({
    "/api/health": None,
    "/api/status": ops.status,
    "/api/desktop/start": ops.desktop_start,
    "/api/desktop/stop": ops.desktop_stop,
    "/api/desktop/act": ops.desktop_act,
    "/api/sandbox/run": ops.sandbox_run,
})
