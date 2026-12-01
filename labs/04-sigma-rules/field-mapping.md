# Field mapping — Sigma fields to Wazuh fields

Sigma is backend-agnostic: a rule names fields, and the backend
decides what those names mean in its own data. That is the whole
point of Sigma — one rule, many backends — and it is also the part
that trips people up, because a field name that means nothing to
your backend matches nothing.

The rules in this repo are written for the lab's backend, Wazuh,
so they use Wazuh's field names. If you point these rules at a
different SIEM, you translate the fields first — that is what
Sigma pipelines do. The table below is the translation for this
lab.

## The mapping

| Sigma field (as written) | Wazuh field (in the alert) | Where it comes from |
| --- | --- | --- |
| `full_log` | `full_log` | The raw log line, exactly as the agent sent it |
| `srcip` | `data.srcip` | Extracted by the decoder (for example, the SSH decoder pulls the source IP out of a failed login line) |
| `srcuser` | `data.srcuser` | Extracted by the decoder (the account the login was attempted for) |
| `TargetFilename` | `data.path` | File integrity monitoring events carry the changed file's path |
| `Command` | part of `full_log` | The sudo decoder does not split the command out into its own field, so sudo rules match on the raw line |

Two consequences worth understanding:

1. **A field the decoder did not extract does not exist for the
   rule.** The sudo rule matches `COMMAND=/usr/bin/cat
   /etc/shadow` inside `full_log` because there is no separate
   `Command` field in a Wazuh sudo event. If you wanted a clean
   `Command` field, you would write a custom decoder first — that
   is Lab 02's lesson, applied.
2. **The same field name can mean different things on different
   backends.** `srcip` is a Wazuh name. On another backend the
   source IP might be `source.ip` or `src_ip`. The Sigma rule
   stays the same; the pipeline translates. When you run
   `sigma convert`, the backend plugin does that translation for
   you — check its output before you trust it.

## Converting a rule to an OpenSearch query

Wazuh's indexer is OpenSearch-based, so a Sigma rule can be
converted to a Lucene query and run directly against the indexed
alerts — no Wazuh rule needed. That is the fast way to test a
rule's logic before deploying it as a native rule:

```bash
pip install sigma-cli==3.1.0 pysigma-backend-opensearch
sigma convert --without-pipeline -t opensearch_lucene rules/sigma-sudo-command-executed.yml
```

The output is a Lucene query over the index fields. Read it
before you run it: the field names in the query must match the
field names in the Wazuh index (`data.srcip`, `full_log`), and if
they do not, the query matches nothing and you will think the
rule is broken when the conversion is.

One limit, verified while building this repo: the OpenSearch
backend **cannot convert correlation rules** — it fails with
"Backend does not support correlation rules." A correlation's
deployable form, for this backend, is the hand-translated Wazuh
frequency rule (rule 100001), not a Lucene query.

## Converting a rule to a native Wazuh rule

Wazuh has no native Sigma engine and no official Sigma backend —
conversion to a native rule is a hand translation, and this repo
teaches it that way on purpose. The pattern, used in
`wazuh/local_rules.xml`:

- A Sigma `selection` becomes a Wazuh `<match>` (substring) or
  `<regex>` (pattern) on the log line, or a `<field>` match on a
  decoded field.
- A Sigma `condition: selection and not filter` becomes a Wazuh
  rule with `<if_sid>` on the parent rule and a `<match>` that
  excludes the filtered case — or, more honestly, you drop the
  filter from the native rule and handle the exception in triage.
- A Sigma `correlation` (`event_count`, `timespan`, `gte`)
  becomes a Wazuh frequency rule: `<if_sid>` on the single-event
  rule, `frequency` for the count, `timeframe` for the window,
  `<same_srcip />` for the grouping. Rule 100001 in
  `local_rules.xml` is exactly this translation of the Sigma
  brute-force correlation.
- A Sigma `logsource` of `file_event` becomes a child of a FIM
  rule (`<if_sid>554</if_sid>` for file creation), with the path
  in `<match>`. Rule 100002 is exactly this translation.

Two limits of the Wazuh rule engine to know about before you
translate:

- **No OR logic.** A Wazuh rule cannot say "match A or match B"
  in one rule. A Sigma rule with `condition: selection_a or
  selection_b` becomes two Wazuh rules, one per branch.
- **One `<regex>` per rule.** If your Sigma detection needs two
  patterns, split it into two rules or use `<match>` for the
  simpler one.
