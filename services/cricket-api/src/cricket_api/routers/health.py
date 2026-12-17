"""Health endpoints for Kubernetes probes.

- /healthz (liveness): "is the process alive?" If it fails, Kubernetes restarts the pod.
  Must never check dependencies, or a database blip restarts every pod at once.
- /readyz (readiness): "can this pod take traffic now?" If it fails, the pod is removed
  from the Service endpoints but not restarted. Dependency checks (database, Claude
  API) will be added here when those dependencies exist.
"""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/healthz")
def liveness() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/readyz")
def readiness() -> dict[str, str]:
    return {"status": "ready"}
