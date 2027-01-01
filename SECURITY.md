# Security

Do not put vulnerability details in a public issue. Use **Report a vulnerability** on the repository's [Security tab](https://github.com/raisulisrahat/devops-lab/security). If that button is missing, open an issue that asks for a private contact and leave the details out.

## What the controller trusts

The controller runs as your user and can start, change and delete lab VMs. It listens on `127.0.0.1` by default.

The portal refuses requests that other websites send and host names it does not know. `DEVLAB_ALLOWED_HOSTS` adds names.

Lab actions, the terminal and the JSON API need no login. Accounts only label progress. Anyone who can reach the port can control the labs, so do not pass `--host 0.0.0.0` on a network you do not trust.

Lab VMs are disposable and some are insecure on purpose. Do not put real credentials in one.

## What counts as a finding

- A web page or another machine controls the portal while it listens on `127.0.0.1`.
- Code in a lab VM reads or changes files on the host.
- A request makes the controller run a command on the host that it should not run.
- Passwords or session tokens reach logs, pages or the API.

A weakness inside a lab VM is usually the exercise. Report it as a bug if it breaks the lab.
