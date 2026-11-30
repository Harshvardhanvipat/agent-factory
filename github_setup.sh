#!/usr/bin/env bash
# github_setup.sh - creates the GitHub repo, labels, milestones and starter issues.
# Run from INSIDE the project folder created by bootstrap.sh.
# Usage: bash github_setup.sh [repo-name] [--public|--private]
# Needs: GitHub CLI (gh) logged in. Run `gh auth login` first. No tokens go in this script.
set -euo pipefail

command -v gh >/dev/null 2>&1 || { echo "Install the GitHub CLI first: https://cli.github.com"; exit 1; }
gh auth status >/dev/null 2>&1 || { echo "Not logged in. Run: gh auth login"; exit 1; }
[ -d .git ] || { echo "Run this from inside the project folder (where .git is)."; exit 1; }

if [ "${1:-}" = "--add-to-project" ]; then
  : "${PROJECT_NUMBER:?Set PROJECT_NUMBER first, e.g. PROJECT_NUMBER=1 bash github_setup.sh --add-to-project}"
  gh issue list --state open --limit 200 --json url --jq '.[].url' | while read -r url; do
    gh project item-add "$PROJECT_NUMBER" --owner "@me" --url "$url" >/dev/null && echo "  + added $url"
  done
  exit 0
fi

REPO="${1:-$(basename "$PWD")}"
VIS="${2:---public}"

echo "Creating repo '$REPO' ($VIS)..."
gh repo create "$REPO" "$VIS" --source=. --remote=origin \
  --description "Miniature AI enablement platform: skills marketplace, eval-gated releases, control tower" \
  --push

echo "Creating labels..."
mk_label() { gh label create "$1" --color "$2" --description "$3" --force >/dev/null; }
mk_label "layer:product"       "5319e7" "Users, PRD, metrics, roadmap"
mk_label "layer:app"           "0e8a16" "RAG, agents, skills, MCP"
mk_label "layer:eval"          "fbca04" "Datasets, judge, regression gates"
mk_label "layer:platform"      "1d76db" "IaC, containers, GitOps, CI/CD"
mk_label "layer:security"      "d93f0b" "Guardrails, scanning, threat model"
mk_label "layer:observability" "0052cc" "Latency, cost, SLOs, dashboards"
mk_label "layer:enablement"    "c5def5" "Docs, onboarding, communication, career"
mk_label "type:decision"       "bfdadc" "Needs an ADR"

echo "Creating milestones..."
mk_ms() { gh api "repos/{owner}/{repo}/milestones" -f title="$1" -f description="$2" >/dev/null; }
mk_ms "M1 Foundations (weeks 1-2)"           "Python, API basics, repo, PRD v0"
mk_ms "M2 First product + evals (weeks 3-4)" "ISM assistant with cited answers and a measured eval set"
mk_ms "M3 Skills + MCP (weeks 5-6)"          "MCP server, Claude Code plugin, guardrails"
mk_ms "M4 Platform + production (weeks 7-8)" "Cloud deployment, secure CI, eval-gated releases, dashboards"
mk_ms "M5 Adoption + career (weeks 9-12)"    "Control tower, threat model, write-ups, applications"

echo "Creating issues..."
mk_issue() { # title, label, milestone, body
  gh issue create --title "$1" --label "$2" --milestone "$3" --body "$4" >/dev/null
  echo "  + $1"
}
M1="M1 Foundations (weeks 1-2)"
M2="M2 First product + evals (weeks 3-4)"
M3="M3 Skills + MCP (weeks 5-6)"
M4="M4 Platform + production (weeks 7-8)"
M5="M5 Adoption + career (weeks 9-12)"

mk_issue "Set up decision log habit and ADR 0002 (choose dataset)" "layer:enablement,type:decision" "$M1" "Write ADR 0002: why the ISM (or another dataset). Done = ADR merged."
mk_issue "FastAPI skeleton with tests and type hints" "layer:app" "$M1" "Small CRUD API, pytest, CI later. Done = tests pass locally."
mk_issue "First direct Claude API call with structured output" "layer:app" "$M1" "System prompt, JSON output with answer and control_ids. Done = script plus notes in learning log."
mk_issue "PRD v0: users, jobs-to-be-done, success metrics" "layer:product" "$M1" "Fill docs/01-prd.md. Done = reviewed by one other person."

mk_issue "ISM ingestion and chunking" "layer:app" "$M2" "Parse, chunk, embed, store. Done = ingestion runs end to end."
mk_issue "Retrieval and cited answers endpoint" "layer:app" "$M2" "Answers must cite specific controls. Done = endpoint returns answer plus sources."
mk_issue "Hand-write eval set (30-50 questions)" "layer:eval" "$M2" "Questions, expected answers, expected source controls. Done = dataset committed."
mk_issue "Reusable eval runner with LLM judge" "layer:eval" "$M2" "Standalone tool. Spot-check judge grading by hand. Done = results table in README."

mk_issue "MCP server (read-only infra tooling)" "layer:app" "$M3" "TypeScript. Wrap read-only Kubernetes or Terraform queries. Done = works from Claude Code."
mk_issue "Claude Code plugin with 2-3 skills" "layer:app" "$M3" "Example: Terraform review, incident summariser. Done = installable plugin in skills/."
mk_issue "Guardrails: permissions, confirmations, action logging" "layer:security" "$M3" "Read-only defaults, confirmation for risky steps, full logs. Done = demo plus ADR."

mk_issue "Terraform and GitOps deployment" "layer:platform" "$M4" "Deploy the app with Terraform and Argo CD. Done = live deployment from git."
mk_issue "CI pipeline: tests, SAST, SCA, container scan, secrets scan" "layer:security" "$M4" "GitHub Actions. Done = PRs blocked on failures."
mk_issue "Eval-gated skill promotion (incubator to marketplace)" "layer:platform" "$M4" "A skill is promoted only if evals pass. Done = pipeline demonstrates a blocked and a passed release."
mk_issue "Dashboards: latency, token cost, eval scores, SLOs" "layer:observability" "$M4" "Define two SLOs with burn-rate alerts. Done = dashboard screenshot in docs."

mk_issue "Control tower view: adoption and quality metrics" "layer:product" "$M5" "One-page view a manager can read in 30 seconds."
mk_issue "Threat model and prompt-injection test set" "layer:security" "$M5" "Done = test set runs in CI."
mk_issue "Publish write-up 1 and update LinkedIn" "layer:enablement" "$M5" "What I built, what failed, what I measured."
mk_issue "Roadmap v1 and stakeholder update" "layer:product" "$M5" "Prioritised roadmap plus a one-page update written for a non-technical reader."

cat <<'EOF'

Repo, labels, milestones and issues are created.

Optional: put the issues on a GitHub Project board.
  1. gh auth refresh -s project
  2. gh project create --owner "@me" --title "Agent Factory roadmap"
  3. gh project list --owner "@me"       (note the project number)
  4. PROJECT_NUMBER=<number> bash github_setup.sh --add-to-project
     (or just add issues from the Project page in the browser)
EOF
