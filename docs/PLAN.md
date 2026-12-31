# DevOps Learning Lab: Open-Source Product Plan

A web-based, hands-on DevOps learning lab that runs on the learner's own machine (VirtualBox + Vagrant), is open source at its core, and earns revenue through paid subscriptions.

## 1. Vision and principles

**Vision:** let anyone learn DevOps by doing, on their own computer, with no cloud bill and no setup pain.

**Principles**

- **Hands-on first:** every concept ends in a lab the learner runs and breaks.
- **Local first:** works offline after the first download; no cloud account needed.
- **Open core:** the platform is open source; the paid layer adds convenience, depth and support, not basic access.
- **Reproducible:** every lab is code (Vagrantfile, provision script, checker), so anyone can read, fix and contribute.

## 2. Target users

- Beginners and career changers moving into DevOps/SRE.
- Sysadmins and developers upskilling to containers, Kubernetes and CI/CD.
- Bootcamps, universities and company training teams (later, the highest-value segment).

## 3. Product scope

### Web portal (runs on localhost)

- Roadmap view with progress per stage
- Guide pane (markdown) beside an in-browser terminal (xterm.js or ttyd over SSH)
- Lab controls: start, stop, reset to snapshot, destroy
- Check button that runs the lab's validator and shows pass/fail with hints
- Pre-flight page: checks RAM, CPU, disk, VirtualBox/Vagrant versions, Hyper-V conflicts

### Lab engine

- Each lab is a folder: `guide.md`, `Vagrantfile`, `provision.sh`, `check.sh`, `meta.yaml`
- Pre-built base boxes (Ubuntu LTS with common tools) so labs start in seconds
- Linked clones and snapshots to save disk and give instant resets

### Curriculum (11 stages)

| Stage | Topic |
|---|---|
| 0 | Linux, Git, networking |
| 1 | Bash/Python automation |
| 2 | Docker and Compose |
| 3 | CI/CD |
| 4 | Terraform/OpenTofu and Ansible |
| 5 | Kubernetes and Helm |
| 6 | Observability (Prometheus, Grafana, Loki) |
| 7 | GitOps (Argo CD) |
| 8 | DevSecOps |
| 9 | Reliability, chaos and incident response |
| 10 | Capstone |

## 4. Open-source strategy

**Model: open core.** Everything needed to run the lab and learn the fundamentals is open. Paid features sit on top.

| Part | License | Notes |
|---|---|---|
| Platform (web portal, controller, lab engine, CLI) | Apache-2.0 (or AGPL-3.0 if you want to stop others reselling it as a hosted service) | Apache-2.0 is the most adoption-friendly; AGPL protects your future hosted offering |
| Free curriculum (stages 0 to 3) | CC BY-SA 4.0 for guides, Apache-2.0 for lab code | Builds trust and a contributor base |
| Premium curriculum (stages 4 to 10, advanced scenarios) | Proprietary or source-available, distributed to subscribers | The main paid value |
| Brand name and logo | Trademark, not open | Lets forks exist without confusing the market |

**Contribution setup:** public GitHub/GitLab repo, CONTRIBUTING guide, lab template, issue labels (`good first lab`), a Code of Conduct, and a Developer Certificate of Origin (DCO) or CLA so you keep the right to offer a commercial edition.

> **Honest trade-off:** anything in the open repo can be used free by anyone. Keep paid content and paid services clearly outside it, and sell what people actually value: time saved, updates, assessment, support.

## 5. Monetization: subscription tiers

Because the lab runs locally, you are not selling compute. You sell content, convenience, credentials and support.

| Feature | Community (free) | Pro (individual) | Team / Academy |
|---|---|---|---|
| Platform and engine | Yes | Yes | Yes |
| Stages 0 to 3 | Yes | Yes | Yes |
| Stages 4 to 10, advanced and incident labs | No | Yes | Yes |
| New labs monthly and version updates | Limited | Yes | Yes |
| Pre-built box downloads (fast mirror) | Slow/self-build | Yes | Yes |
| Auto-graded capstone and certificate | No | Yes | Yes |
| Cloud progress sync across devices | No | Yes | Yes |
| Solution walkthroughs and video guides | No | Yes | Yes |
| Team dashboard, cohorts, SSO, custom labs | No | No | Yes |
| Support | Community forum | Email/community | Priority and onboarding |

**Other revenue ideas:** one-off premium lab packs (for example "Kubernetes for CKA/CKAD"), certification-prep bundles, sponsorship from tool vendors, paid workshops, and a hosted cloud-lab option later for people who can't run VMs.

**Pricing starting point (test it):** Pro at a low monthly price with a discounted annual plan, a lifetime deal for early supporters, and per-seat pricing for teams. Validate with a waitlist before fixing numbers.

**Payments and licensing mechanics:** use a merchant-of-record service (such as Paddle or Lemon Squeezy) or Stripe, depending on which one supports payouts in your country. Premium content is delivered through a signed license key or login token that the portal checks; keep the check simple and don't build heavy DRM, since it hurts honest users and won't stop determined ones.

## 6. Architecture

- **Frontend:** React (or plain HTML + htmx) with xterm.js terminal and markdown renderer.
- **Controller (host):** FastAPI or Node service that drives `vagrant up/halt/destroy/snapshot`; it must run on the host, not inside a VM.
- **Lab runtime:** VirtualBox + Vagrant; multi-VM labs on a private network.
- **Checks:** `vagrant ssh -c ./check.sh`, results returned as JSON.
- **Storage:** SQLite locally for progress; a small cloud API (accounts, licenses, sync) for paid features.
- **Content delivery:** premium packs downloaded as signed archives after the license check.
- **Packaging:** installer or script for Windows, Linux and macOS (Intel); docs for host prerequisites.

## 7. Legal and licensing checks (do these early)

> I'm not a lawyer, so confirm each point before launch.

- **VirtualBox:** the core is GPLv3, but the Extension Pack has a separate license with limits on commercial use. Don't bundle or require it.
- **Vagrant, Terraform and Packer:** HashiCorp moved these to the Business Source License. Read it against your use case, and consider OpenTofu (open source) instead of Terraform. Also evaluate libvirt or Multipass as alternative backends.
- **Distributing boxes:** check the redistribution terms of the base OS and any bundled software.
- **Third-party content:** write all guides and labs yourself; don't copy vendor docs or exam material, and don't use exam dumps.
- **Privacy:** if you add accounts and sync, publish a short privacy policy and collect the minimum data.

## 8. Roadmap and milestones

### Phase 0: Validate (weeks 1 to 2)

- Pick the name, license and repo; set up the landing page and waitlist
- Build one polished lab: "fix a broken Docker Compose app"
- Share with 10 to 20 learners and collect feedback

### Phase 1: Open-source MVP (weeks 3 to 6)

- Web portal, controller, terminal, guide pane, check button, progress
- Pre-built base box and pre-flight checker
- Stages 0 to 2 published as the free curriculum
- Public launch of the repo, docs and contribution guide

### Phase 2: Multi-VM and CI/CD (weeks 7 to 10)

- Multi-machine labs, snapshots and reset
- Stages 3 and 4 (Gitea + runner, Ansible, OpenTofu)
- Community feedback loop; fix onboarding friction

### Phase 3: Premium launch (weeks 11 to 16)

- Accounts, license keys, premium content delivery, payments
- Stages 5 to 8 (Kubernetes, observability, GitOps, DevSecOps) as Pro content
- Auto-graded capstone and certificate
- Launch Pro with early-bird and lifetime pricing

### Phase 4: Growth and teams (weeks 17 to 26)

- Stage 9 incident and chaos labs, Stage 10 capstone
- Team dashboard, cohorts, custom lab support
- Videos, blog, workshops, vendor sponsorships

## 9. Go-to-market

- Publish free labs and blog posts that rank for beginner DevOps searches.
- Share on Reddit (r/devops, r/sysadmin), Hacker News, Dev.to, LinkedIn and YouTube with short lab walkthroughs.
- Ask early users for testimonials and contributions; credit contributors publicly.
- Partner with bootcamps and training groups for the Team tier.

## 10. Costs

- **Fixed:** domain, hosting for the license/sync API and box mirror, email, payment fees, optional CDN for large box downloads.
- **Time:** content creation is the biggest cost. Budget several hours per lab for writing, testing and maintaining.
- **Maintenance:** tool versions change often; plan a regular update cycle and automated lab tests (run each lab's solution script in CI and assert the checker passes).

## 11. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Heavy labs fail on low-RAM machines | Resource requirements per lab, pre-flight check, one heavy lab at a time |
| Slow first-time setup frustrates users | Pre-built boxes, mirror downloads, clear install guide |
| Free users never convert | Keep the free tier genuinely useful, but put depth, certificates and updates in Pro |
| Forks resell your content | Keep premium content outside the open repo, use trademark, consider AGPL for the platform |
| Tool license changes (Vagrant, Terraform) | Abstract the runtime behind an interface; support OpenTofu and an alternate VM backend |
| Content goes stale | CI that tests every lab on schedule; versioned lab packs |
| Solo burnout | Ship small, recruit contributors early, limit scope per phase |

## 12. Success metrics

- **Phase 1:** 100 GitHub stars, 50 completed first labs, 10 contributors or issue reporters
- **Phase 3:** first paying subscribers; waitlist-to-paid conversion above 3 to 5 percent
- **Phase 4:** lab completion rate above 40 percent, monthly churn under 5 percent, first team customer

## 13. Immediate next steps

1. Choose a project name and check that the domain and repo name are free.
2. Decide the platform license (Apache-2.0 vs AGPL-3.0).
3. Confirm the host OS and RAM target for the minimum supported machine.
4. Build the first lab end to end (Vagrantfile, guide, checker) and put it in the browser.
5. Open the repo with README, license, contributing guide and a landing page with a waitlist.
