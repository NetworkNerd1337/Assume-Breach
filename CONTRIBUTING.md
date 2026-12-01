# Contributing to Assume Breach

Thanks for helping make the labs better. The fastest contribution is
a good issue — you do not need to write code to be useful here.

## Reporting a mistake

Something wrong, a command that failed, a confusing explanation, or a
topic you wish was here? Open an issue on GitHub and include:

1. Which lab and which step (for example, "Lab 03, step 4").
2. The exact command you ran and the exact error you got — copy and
   paste, do not paraphrase.
3. Your environment: OS, Docker version (`docker --version`),
   Wazuh version (`docker compose images`), Python version
   (`python3 --version`).

Before opening an issue, check that the stack is up
(`docker compose ps` in the Wazuh directory) and that you are in the
lab directory you think you are in.

## What never to put in an issue

Never paste credentials, tokens, private keys, account names, real
public IP addresses, or real hostnames. The labs use only local,
fictional machines — keep it that way. Security problems go to the
repository owner privately, not through a public issue.

## Contributing a fix or a lab

1. Fork the repository and create a branch for your change
   (`git checkout -b fix/lab-03-typo`).
2. Keep changes small and focused — one lab, one idea per pull request.
3. Every Python file must pass. Before opening a pull request, run:
   - `python -m py_compile` on every `.py` file you touched.
   - `python -m pytest tools/tests -q` from the repository root —
     all tests must pass, with no Wazuh or Docker running.
   - `bash -n` on every shell script you touched.
4. Every Sigma rule must pass `sigma check` (sigma-cli 3.1.0) and
   every Wazuh XML file must be well-formed XML.
5. Every Atomic Red Team test ID in a lab README must exist in the
   Atomic Red Team repository with a Linux test — link the technique
   file in the pull request.
6. Every file a lab README references must exist at the path the
   README states.
7. No placeholder text, no fake outputs. If a step cannot be tested,
   say so in the README and mark which output comes from
   documentation rather than a live run. Example outputs in lab
   READMEs are labelled as examples.
8. Match the style of the lab you are editing: plain language,
   working code first, explanation second.
9. If you change a pinned version in `requirements.txt`, say how you
   verified the new one (PyPI page, fresh install) in the pull
   request.
