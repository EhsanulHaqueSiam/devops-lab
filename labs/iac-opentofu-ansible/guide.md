# Provision and configure a web server with OpenTofu and Ansible

In `~/iac`, OpenTofu generates a JSON file and Ansible configures nginx to serve it. Both configurations contain errors. Fix them so the server returns the production settings on port 8082.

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

3. Test `curl -s http://localhost:8082/` and press **Check my work**.

## What you'll learn

- Initialize an OpenTofu project, review the plan and apply it.
- Use OpenTofu output in an Ansible playbook.
- Configure nginx so a second playbook run leaves the server unchanged.
