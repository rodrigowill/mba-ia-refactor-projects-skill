# Architecture Audit Report Template (Phase 2)

Use this exact structure to present the **Phase 2** audit report.

## Formatting Rules

1. **Order strictly by severity:** `CRITICAL` → `HIGH` → `MEDIUM` → `LOW`.
2. **Use exact Catalog IDs:** Every finding header MUST include the exact `AP-XX` code and severity from `references/antipatterns-catalog.md` (e.g., `### [MEDIUM] AP-09: N+1 Queries & Missing Referential Integrity`). Do not renumber or reassign IDs.
3. **Complete sweep across all severities:** Check all 14 catalog entries (`AP-01` through `AP-14`). Do NOT omit `MEDIUM` or `LOW` findings (such as N+1 queries, duplicated validations, magic numbers, or cryptic variable names) just because `CRITICAL`/`HIGH` findings were already reported.
4. **Exact locations:** Every finding MUST cite verified file path(s) and line number(s) (e.g., `src/models.py:105` or `src/server.js:38-78`). Never guess line numbers.
5. **Actionable descriptions:** Cite the concrete symbol, query, route, literal, or API found in the code — avoid vague remarks like "bad code".
6. **Deprecated APIs:** If any deprecated APIs are detected (e.g., `datetime.utcnow()`, `Model.query.get()`, `new Buffer()`), explicitly include them under `AP-08` with the modern replacement.
7. **Mandatory Confirmation Gate:** At the end of the report, **STOP and wait for explicit user confirmation** before modifying, creating, or deleting any project files.

---

## Report Template

```markdown
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <project-folder-name>
Stack:   <Language> + <Framework>
Files:   <N> analyzed | ~<LOC> lines of code

## Summary
CRITICAL: <c> | HIGH: <h> | MEDIUM: <m> | LOW: <l>

## Findings

### [CRITICAL] <Anti-Pattern Name>
- **File:** `<relative/path/to/file>:<line-or-range>`
- **Description:** <Concrete description of what was found in the code.>
- **Impact:** <Security, architectural, or operational risk.>
- **Recommendation:** <Specific MVC / SOLID / security fix to apply in Phase 3.>

### [HIGH] <Anti-Pattern Name>
- **File:** `<relative/path/to/file>:<line-or-range>`
- **Description:** <Concrete description — if Deprecated API, name the obsolete API and version.>
- **Impact:** <Maintainability, reliability, or compatibility impact.>
- **Recommendation:** <Specific modern replacement or structural fix.>

### [MEDIUM] <Anti-Pattern Name>
- **File:** `<relative/path/to/file>:<line-or-range>`
- **Description:** <Concrete description.>
- **Impact:** <Performance, consistency, or maintainability impact.>
- **Recommendation:** <Specific fix.>

### [LOW] <Anti-Pattern Name>
- **File:** `<relative/path/to/file>:<line-or-range>`
- **Description:** <Concrete description.>
- **Impact:** <Readability or idiomatic quality impact.>
- **Recommendation:** <Specific fix.>

================================
Total: <total> findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

## Saving the Report (When Requested)

If the user asks to save the report or when documenting the audit, write the exact Markdown content of the report (excluding the interactive `[y/n]` prompt line if saving as a standalone file) to the requested path (e.g., `reports/audit-project-N.md`).
