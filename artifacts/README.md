# Finished files of the practice lessons

One folder per practice lesson that adds files to the repository. Each folder holds the files as they are at the end of
that lesson, at the same paths as in your copy. Use them when you lose your place, when a file in your copy does not
work, or when you follow the course without Copilot cloud agent.

To use a file, copy it into your copy of incidentdesk at the same path. For example,
`2-3-agent-ready-issue/.github/ISSUE_TEMPLATE/agent-task.yml` goes to `.github/ISSUE_TEMPLATE/agent-task.yml`. Copy only
the files of the lesson you are on: later lessons change some of them.

Nothing in this folder runs. GitHub reads workflows, issue forms, CODEOWNERS and agent profiles only from the
repository's own `.github` folder, not from here.

| Lesson | Folder | Files |
| --- | --- | --- |
| How Copilot Cloud Agent Works: Its First Issue, Session Log and Instructions | `1-7-first-run` | `.github/copilot-instructions.md` |
| An Agent-Ready Issue: Inputs, Outputs and Success Criteria for #12 | `2-3-agent-ready-issue` | `.github/ISSUE_TEMPLATE/agent-task.yml` |
| A Planner Agent That Cannot Execute Writes a Structured Plan for #12 | `2-5-planner-agent` | `.github/agents/planner.agent.md`, `docs/plans/12.md` |
| Validating the Plan and Holding the Merge Until a Person Approves | `2-6-validating-the-plan` | `.github/workflows/plan-check.yml`, `.github/CODEOWNERS` (put your GitHub username in place of `@your-github-handle`) |
| Custom Agent Profiles: a Test-Writer Agent with Its Own Instructions and Tools | `3-2-test-writer-agent` | `.github/agents/test-writer.agent.md` |
| Tool Permissions per Agent: What It Can Call vs What It Should Call | `3-3-security-reviewer-agent` | `.github/agents/security-reviewer.agent.md` |
| copilot-setup-steps.yml and the Firewall: an Environment Where Tests Can Run | `4-2-copilot-setup-steps` | `.github/workflows/copilot-setup-steps.yml` |
| A Workflow That Calls the Agent: Copilot CLI with the Built-In GITHUB_TOKEN | `4-4-workflow-calls-the-agent` | `.github/workflows/explain-failed-tests.yml` |
| Scoping Memory to the Task: Path-Specific Instructions and Copilot Memory | `5-2-path-specific-instructions` | `.github/instructions/migration.instructions.md` |
| Sessions of #24: a Plan File and a Progress Log Carry the Migration | `5-3-plan-and-progress-log` | `docs/plans/24.md`, `docs/progress/24.md`, `docs/decisions.md` (written by the agent in our run) |
| Replacing the Test-Writer Mid-Epic, and Retiring the Old One on the Record | `7-9-replacing-the-test-writer` | `.github/agents/test-writer.agent.md` (the new version), `.github/agents/docs-writer.agent.md`, `docs/plans/44.md`, `docs/plans/94.md`, `docs/mobile-api.md` |
| Push Protection and Copilot Hooks: a Secret, a Command, a Config Change Stopped | `8-4-1-copilot-hooks` | `.github/hooks/guard.json`, `.github/hooks/guard.sh` |
| Least Privilege: Workflow Tokens, the Agent's Own Access, and OIDC | `8-5-oidc-workflow` | `.github/workflows/democloud-identity.yml` |
| A Controlled Path for #47: a Production Environment the Agent Cannot Pass | `8-6-production-environment` | `.github/workflows/deploy.yml` |

Plans, progress logs and documents written by an agent are the ones from our recorded run. Your agent writes its own,
and they will differ in wording.

The recorded runs themselves (issues, pull requests, Copilot session logs) are in the public copy of the repository
where the course was recorded: https://github.com/termidy/demosoft-incidentdesk-v2
