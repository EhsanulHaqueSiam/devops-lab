# Provision and configure a web server with OpenTofu and Ansible

Infrastructure as Code (IaC) often pairs **OpenTofu** (declarative provisioning) with **Ansible** (server configuration). In `~/iac`, you have a broken OpenTofu project and a broken Ansible playbook.

## Goal

- OpenTofu generates `~/iac/generated/app.json` with `"environment": "production"` and `"port": 8082`.
- Ansible installs and configures `nginx` to serve that JSON on port **8082**.
- `curl -s http://localhost:8082/` returns:

```json
{"environment":"production","managed_by":"opentofu","port":8082}
```

## Steps

1. Inspect and fix `~/iac/tofu/main.tf`, then initialize and apply:

   ```bash
   cd ~/iac/tofu
   tofu init
   tofu plan
   tofu apply
   ```

2. Inspect and fix the `listen` port in `~/iac/ansible/site.yml`, then run Ansible:

   ```bash
   cd ~/iac/ansible
   ansible-playbook -i inventory.ini site.yml
   ```

3. Test `curl -s http://localhost:8082/` and press **Check**.

## What you'll learn

- Initializing, planning, and applying OpenTofu configurations
- Passing IaC outputs into Ansible configuration management
- Writing idempotent Ansible tasks for `nginx`
