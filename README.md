# .github

fivetaku 계정의 공개 저장소에 적용되는 기본 커뮤니티 설정입니다.

- `.github/FUNDING.yml` — 개별 `FUNDING.yml`이 없는 모든 공개 저장소에 Sponsor 버튼을 표시합니다.

## Reusable plugin CI

`.github/workflows/plugin-check.yml` validates a Claude Code plugin repo:
`claude plugin validate --strict`, JSON/bash/Python syntax, and no `AskUserQuestion`
in command/skill `allowed-tools`. Optional `test-command` runs the plugin's own tests.

```yaml
# .github/workflows/ci.yml in a plugin repo
name: ci
on: [push, pull_request, workflow_dispatch]
jobs:
  plugin:
    uses: fivetaku/.github/.github/workflows/plugin-check.yml@main
```
