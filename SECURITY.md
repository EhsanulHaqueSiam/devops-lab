# Security

Keep vulnerability details private. Use **Report a vulnerability** on the repository's [Security tab](https://github.com/raisulisrahat/devops-lab/security). If that button is missing, open an issue that asks for a private contact and leave the details out.

## What the controller trusts

The controller runs as your user and can start, change and delete lab VMs. It listens on `127.0.0.1` by default.

The portal refuses requests that other websites send and host names it does not know. `DEVLAB_ALLOWED_HOSTS` adds names.

Anyone who can reach the controller port can control the labs through the portal, terminal or JSON API. Logging in separates learner progress. It does not restrict access to the VMs. Never use `--host 0.0.0.0` on an untrusted network.

Some lab VMs have deliberate security flaws. Never put real credentials in a lab VM.

## What counts as a finding

- A web page or another machine controls the portal while it listens on `127.0.0.1`.
- Code in a lab VM reads or changes files on the host.
- A request makes the controller run a command on the host that it should not run.
- Passwords or session tokens reach logs, pages or the API.

A weakness inside a lab VM is usually the exercise. Report it as a bug if it breaks the lab.
