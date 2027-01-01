# RHCE practice lab: Ansible roles, Jinja2 templates and playbooks

Practice Ansible automation in `~/rhce`. These independent tasks cover public RHCE objectives.

## Tasks

1. In `~/rhce/ansible.cfg`, set `inventory = ./inventory.ini` and `roles_path = ./roles`. In `~/rhce/inventory.ini`, add `localhost ansible_connection=local` to the `[webservers]` group.
2. Create the role in `~/rhce/roles/webapp`. Use `templates/index.html.j2` to render `{{ app_banner }}`. In `tasks/main.yml`, install nginx, render the template to `/var/www/rhce/index.html` and configure nginx to listen on port 8096.
3. Create `~/rhce/site.yml` for the `webservers` group. Set `become: true` and `app_banner: "RHCE Practice Passed"`. Apply the `webapp` role.
4. Run `cd ~/rhce && ansible-playbook site.yml`. Verify that `curl -s http://127.0.0.1:8096/` prints `RHCE Practice Passed`.

Press **Check my work** when you finish.
