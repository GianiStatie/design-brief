# Design

Where design decisions for this project are made. If these files and the
product disagree, fix one of them in the same change.

## Short version

- **Direction:** _one or two sentences; see {{link:direction}}._
- **Pillars, ranked:** _1 … · 2 … · 3 …_ When two clash, the higher one wins.
- **Process:** size the change, use the screen, design what the size asks
  for, check, show the owner. `.design-brief/method/process.md`.
- **Feedback:** every owner remark lands in a doc, a rule or a check, and gets
  a row in {{link:feedback_log}}.

## Where things live

| What | File | Changes |
|---|---|---|
| What the product is, and the questions a design answers | {{link:compass}} | Rarely |
| The brief: who, jobs, feel, ranked pillars, constraints | {{link:direction}} | Rarely |
| The rules every screen follows | {{link:rules}} | With a decision |
| The screen map, and one spec a screen | {{link:screens_index}} | With each screen |
| What was taken from elsewhere, one card an idea | {{link:references_index}} | Append only |
| Owner remarks, and where each landed | {{link:feedback_log}} | Append only |

The method and the platform packs ({{packs}}) are the kernel's, under
`.design-brief/`; `design-brief upgrade` refreshes them.
