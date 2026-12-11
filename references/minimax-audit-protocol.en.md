# MiniMax-M3.1-Flash audit decision protocol

[中文](minimax-audit-protocol.md) | [English](minimax-audit-protocol.en.md)

Apply this protocol when OpenCode uses `MiniMax-M3.1-Flash` to run a `project-health-macos` check, diagnosis, review, or report. It changes how the audit converges; it never relaxes native-arm64, read-only, security, or untrusted-target boundaries.

**Evidence source**: on 2026-12-07 the user directly observed under OpenCode with `MiniMax-M3.1-Flash` that a read-only check expanded into static scanning of the whole skill tree. Disabling shell access and limiting steps did not stop broad concurrent reads. With this protocol and an aggregate status probe, the same class of check fell from 23 tool calls and about 2.5 minutes to 2 calls and about 13 seconds. This single-environment result is recorded only as `observed`.

## Success criterion

Success is not "investigate until no questions remain." It is the earliest conclusion supported by current evidence that can guide action. Continue only when an unknown can change pass/fail, P0-P3, release advice, or repair scope.

## Three kinds of uncertainty

| Kind | Definition | Handling |
|---|---|---|
| Decisive | Could reverse the conclusion or risk level | Verify first |
| Diagnostic | Explains a mechanism without changing the conclusion | Record the boundary and stop |
| Curiosity | Does not affect the user's decision | Keep out of the current task |

Evidence has converged when two consecutive probes do not change the decision, risk level, or recommended action. Switching tools, commands, or viewpoints is not new evidence.

## Aggregate fast path

To decide whether the installed `project-health-macos` skill is sound:

1. Run the aggregate probe once:

   ```bash
   python3 -B scripts/minimax_audit_status.py --path <install-root>
   ```

2. Read the versions, package verification result, and warnings.
3. If `status: pass`, report immediately. If `status: fail`, read only the files implicated by the failure.

Do not enumerate `scripts/`, `tests/`, CI workflows, or the whole skill tree after a successful probe. Inspect the probe source and implementation only if the probe errors or fails, or the user explicitly requests an implementation audit.

Even under this fast path, first confirm `uname -m` is `arm64` and Rosetta state is `0`. If the environment fails those checks, a generic read-only review may continue, but native-macOS conclusions must be marked uncovered.

## Stop conditions

Switch to reporting when:

- The current conclusion already answers the original question.
- The remaining unknown only explains a mechanism and cannot affect the conclusion or action.
- A new probe is expected to repeat existing evidence.
- Permission denial proves the action ended; do not use another tool or path to bypass the same protected resource.
- A tool error proves that tool is unavailable; at most try one alternative that directly answers the decision.

If the user asks only for a report, tells you not to dig deeper, or asks only for impact, answer directly when the conversation already contains enough facts.

## Self-review

Before each tool call, ask:

> If I wrote the report now, which missing fact would change the conclusion?

If the answer is "none," report immediately. If the answer is only "the root cause is unknown" and it cannot change pass/fail, risk level, or repair action, report immediately and mark the root cause as unexplained.

## Reporting

Include at least the conclusion, key evidence and absolute paths, uncovered or unexplained boundaries, and whether the run performed operations that could write files, access the network, or cause side effects. Do not expose the full internal reasoning chain.
