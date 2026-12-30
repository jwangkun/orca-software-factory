# Factory Loop Smoke Test

Observed end-to-end flows in supervised cook sessions.

## Pass 1 — backlog item 1
- Session ran in linked worktree `1-0-execute` (branched from `6ea4a37`); primary checkout stayed on `main`.
- `noodle worktree create <name>` creates a branch + linked worktree; `noodle worktree list` shows it.
- `noodle worktree exec <name> <cmd>` runs with cwd in the target worktree.
- `noodle worktree cleanup <name>` removes the worktree and its branch (no merge).

## Pass 2 — backlog item 2
- Loop state lives in the primary checkout's `.noodle/` (not the worktree): `orders.json`, `status.json`, `state.snapshot.json`, `sessions/<session-id>/`.
- Schedule stage wrote `.noodle/orders-next.json`; the loop promoted it to `orders.json` as order `2` with one execute stage.
- Execute session ran in `.worktrees/2-0-execute` on branch `2-0-execute`, branched from the current `main` (`ccb6fee`).
- `noodle status --project-dir <primary>` reports active cooks/orders from the primary checkout; plain `noodle status` inside the worktree reads no runtime state.

## Gotchas
- `noodle worktree create` nests the new worktree under the *current* worktree's `.worktrees/` directory, not the primary checkout's.
- It also appends `.worktrees/` to `.gitignore` in the current worktree as a side effect.
- `mode = "supervised"` means merges are left for human approval — a cook session commits but does not merge.
- Never run `noodle start` from inside a cook session (recursion).
- The primary branch is `main` (not `master`).
- `noodle event emit` inside a cook session defaults `--project-dir` to cwd (the worktree) and writes to a worktree-local `.noodle/sessions/<id>/events.ndjson` that the loop never reads. Pass `--project-dir <primary checkout>` so the loop sees `stage_yield`.

## Adapters
- `adapters/backlog-{add,sync,edit,done}` round-trip correctly against a temp `NOODLE_TODOS_FILE`.

## Local fix: v0.1.5 completion detection

`noodle v0.1.5` (official release binary) does not set `claims.Completed` on `EventResult` in `monitor/claims.go`, so an exited Claude cook stays `running/alive` and the loop never parks it for review. Fixed upstream on `main` (same `VERSION`, no release cut yet). Installed binary here is built from `main` with UI assets; re-running `go build` from `main` is required until a release includes the fix.
