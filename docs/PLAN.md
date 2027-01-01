# DevOps Lab product plan

You can run all [current labs](user/labs.md) locally without a subscription. The proposals below do not grant license rights or set purchase terms.

## Direction

Start with beginners, developers and system administrators. Watch for setup problems or confusing check results that prevent learners from finishing their first repair. Once they can finish on their own, try the labs with bootcamps and training teams.

Keep the first lab within the [minimum requirements](user/install.md#requirements). Explore faster base boxes and private networks for labs that need several VMs. Consider another VM provider if VirtualBox installation or licensing prevents learners from running a lab.

## Open-source strategy

The platform license is undecided. Consider Apache-2.0 for broad adoption or AGPL-3.0 for reciprocity on hosted forks. Consider CC BY-SA 4.0 for guides and Apache-2.0 for lab code. Review trademark rights for the name and logo separately.

Keep any future subscriber-only content outside this repository. Decide distribution rights before accepting material for a commercial edition.

## Proposed subscription tiers

| Proposed offer | What learners would get |
| --- | --- |
| Community | Local engine, fundamentals and self-built boxes |
| Pro | Advanced scenarios, monthly updates, faster downloads, walkthroughs, assessments and optional progress sync |
| Team or Academy | Everything in Pro, plus cohorts, single sign-on, custom labs, instructor dashboards and onboarding |

Ask potential customers whether they would pay monthly, annually or per seat before choosing a payment provider. Consider single lab packs, workshops and sponsorships. If we host labs, we will need to pay for compute and isolate each learner's environment.

Before releasing paid packs, decide how to check subscriptions, sign downloads, protect account data and distribute updates. Budget for distribution, hosting, support, course maintenance and compatibility checks.

## Legal and licensing checks

- Do not bundle or require the VirtualBox Extension Pack. Check its separate commercial terms.
- Review the applicable Vagrant, Packer and Terraform licenses for the intended distribution. Consider OpenTofu.
- Verify redistribution rights for the base OS and every bundled tool before publishing boxes.
- Follow the [original content policy](../CONTRIBUTING.md#write-it-yourself).
- Before remote accounts or sync, publish a privacy policy and minimize collected data.

## Validation and release decisions

1. Watch 10 to 20 learners complete the Compose lab. Fix the setup problems they encounter and ask for feedback before launch.
2. Track first-lab completions and contributions. Initial targets were 50 completions, 10 contributors or issue reporters and 100 stars.
3. Try a paid pilot after validating the license and distribution plan. Measure first purchases and waitlist conversion against a 3 to 5 percent target.
4. Before expanding to teams, look for completion above 40 percent, monthly churn below 5 percent and a first team customer.

Recruit maintainers for versioned lab packs and schedule solution runs on VM-capable hosts. Use public walkthroughs, training partnerships and learner stories shared with permission to reach new learners.
