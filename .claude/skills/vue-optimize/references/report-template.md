# Report template

Use this structure. Keep it scannable; no filler.

```
# Vue component analysis

Scope: <N files analyzed, folders>   API style: <Options / script setup / mixed>

## Inventory
| File | Lines | Template | Script | Style | Refs/computed | Children |
(sorted by size, largest first; flag > 300 lines)

## Findings (ranked by impact / effort, max 10)

### 1. <short title>  [Impact: High | Effort: M | Type: Reuse | Performance | Structure]
- Where: path:line, path:line
- Evidence: <what the code does, quoted or paraphrased from the lines you read>
- Why it matters: <one sentence>
- Suggestion: <concrete change: new component/composable name, props or signature, what moves where>
- Estimated gain: <lines removed, renders avoided, requests saved>

(repeat)

## Do first
1. ...
2. ...
3. ...

## Reviewed and fine
<areas checked with no problem, so the reader knows they were covered>

## Appendix: lower-impact items
- path:line  <one line each>

## Not verified
<anything you could not confirm, for example runtime behavior you did not measure>
```

Rules:
- Every finding has a location and evidence. Remove any that you cannot back up.
- Quantify with real numbers (counted lines, counted occurrences), not adjectives.
- State clearly that no files were changed.
