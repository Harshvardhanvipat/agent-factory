# Deployment

**Status: Planned (#12). Nothing in this document is built yet.** Today the service runs
only locally (`uv run uvicorn ... --factory`) and in CI tests.

## Planned shape

```mermaid
flowchart LR
  Main[Merge to main] --> Img[Build image, push to registry]
  Img --> Manifests[Update Kubernetes manifests in Git]
  Manifests --> Argo[Argo CD watches Git]
  Argo --> K8s[Kubernetes cluster]
  TF[Terraform] --> Cloud[Cluster, registry, network, secrets store]
  Cloud --> K8s
```

| Piece | Job |
|---|---|
| Terraform | Creates the infrastructure: cluster, registry, networking, secrets store |
| Container image | The service, built once per commit, same image in every environment |
| Kubernetes manifests | Deployment, Service, probes (`/healthz`, `/readyz`), resource limits |
| Argo CD (GitOps) | Git is the source of truth; the cluster is synced to it, drift is visible |
| Secrets | Injected as environment variables from a secrets store, never in Git (ADR 0003, config.py) |

## Open questions (decide in an ADR with #12)
- Cloud and cluster: managed Kubernetes vs local kind/k3d for the demo.
- Environments: dev and prod, or one.
- Rollout: rolling update vs canary.
