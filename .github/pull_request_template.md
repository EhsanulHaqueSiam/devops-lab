<!--
Read CONTRIBUTING.md before you open a pull request. Solve one problem.
Use a conventional commit title in plain language, such as
"fix(labs): compose checker no longer passes with redis stopped".
-->

## Problem

<!-- Explain the problem in a sentence or two, or name the lab you are adding. Link the issue if there is one. -->

## Change

<!-- Explain how this fixes the problem. If anything behaves differently by default, say that first. -->

## Verification

<!-- Say what you ran and what you saw. State anything you could not check.
For UI changes, include before and after screenshots. -->

For a lab change, on a real VM:

- [ ] Start, then Check fails
- [ ] `solution/solve.sh`, then Check passes
- [ ] Reset, then Check fails again

## Checklist

- [ ] `python -m pytest` passes
- [ ] All content is original, with no copied vendor docs or exam material
- [ ] Commits are signed off with `git commit -s`
