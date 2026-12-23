# Review comments: format and posting

## 05-comments.md

```markdown
# Review: PR <n> — <title>

Proposed verdict: approve | comment | request changes — <one-line reason>
Reviewer's verdict: <set at v05>

## Summary comment
<2–5 sentences: what the PR does as understood, what is good, the blocking points (if any) as a short list, anything the reviewer did not check>

## Inline comments
| # | File:line | Label | Blocking | Comment |
| --- | --- | --- | --- | --- |
| 1 | src/…/QuoteService.java:88 | issue | yes | <comment> |
```

## Writing a comment (Conventional Comments)

Start with the label and decoration, then the point: `issue (blocking): …`, `suggestion (non-blocking): …`, `question: …`, `nitpick: …`, `praise: …`.

- About the code, never the author. "This loop calls the repository per item" not "you call…".
- One point per comment, with the evidence (the line, the failing case, the rule quoted) and a concrete suggestion. A code suggestion stays under 10 lines; use GitHub's ```` ```suggestion ```` block only for a drop-in replacement of the commented lines.
- Ask when unsure: `question:` instead of asserting a defect.
- Nits are optional by definition; never blocking. At most 5.
- Praise only what is specific and true.

## Verdict

| Verdict | When |
| --- | --- |
| approve | no blocking comments; nits and questions may remain |
| comment | questions whose answers decide whether something is blocking, or a partial review |
| request changes | at least one blocking comment |

The reviewer chooses. The proposal is only a starting point.

## Posting with gh (v06, after `approved: post` or `approved: comments only`)

One review with all inline comments, so the author gets one notification. Write the payload to `<workDir>/review-payload.json`:

```json
{
  "event": "COMMENT",
  "body": "<summary comment>",
  "comments": [
    { "path": "src/main/java/…/QuoteService.java", "line": 88, "side": "RIGHT", "body": "issue (blocking): …" }
  ]
}
```

`event`: `APPROVE`, `COMMENT` or `REQUEST_CHANGES`, from the reviewer's verdict (or `COMMENT` for "comments only"). Then:

```bash
gh api --method POST "repos/<flowData.repoSlug>/pulls/<n>/reviews" --input "<workDir>/review-payload.json"
```

A line outside the diff cannot take an inline comment: move it into the summary. Record the returned `html_url` in state.md. Delete the payload file afterwards. Never post twice: if the call fails, show the error and ask before retrying.

Without gh: give the summary and each inline comment ready to paste, in order.
