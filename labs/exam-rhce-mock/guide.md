# RHCE Practice Lab (Ansible Mock Tasks)

*Independent practice tasks aligned with public RHCE Ansible automation objectives.*

## Tasks (in `~/rhce`)

1. **Configuration & Inventory:** Create `~/rhce/ansible.cfg` (`inventory = ./inventory.ini`, `roles_path = ./roles`) and `~/rhce/inventory.ini` with a `[webservers]` group containing `localhost ansible_connection=local`.
2. **Reusable Role & Template:** Create role `~/rhce/roles/webapp` with:
   - `templates/index.html.j2` rendering `{{ app_banner }}`
   - `tasks/main.yml` installing `nginx`, rendering the template to `/var/www/rhce/index.html`, and configuring nginx to listen on port **8096**.
3. **Playbook:** Create `~/rhce/site.yml` targeting `webservers` (`become: true`), setting `app_banner: "RHCE Practice Passed"`, and applying the `webapp` role.
4. **Execute & Verify:** Run `cd ~/rhce && ansible-playbook site.yml`, confirm `curl -s http://127.0.0.1:8096/` prints `RHCE Practice Passed`, and press **Check my work**.
