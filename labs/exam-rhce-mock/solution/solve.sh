#!/usr/bin/env bash
# Reference solution for exam-rhce-mock.
set -euo pipefail

DIR=/home/vagrant/rhce
mkdir -p "$DIR/roles/webapp/tasks" "$DIR/roles/webapp/templates"

cat > "$DIR/ansible.cfg" <<'INI'
[defaults]
inventory = ./inventory.ini
roles_path = ./roles
host_key_checking = False
INI

cat > "$DIR/inventory.ini" <<'INI'
[webservers]
localhost ansible_connection=local
INI

cat > "$DIR/roles/webapp/templates/index.html.j2" <<'J2'
<h1>{{ app_banner }}</h1>
<p>Managed by Ansible on {{ inventory_hostname }}</p>
J2

cat > "$DIR/roles/webapp/tasks/main.yml" <<'YAML'
---
- name: Install nginx
  ansible.builtin.apt:
    name: nginx
    state: present
    update_cache: true

- name: Ensure webroot
  ansible.builtin.file:
    path: /var/www/rhce
    state: directory
    mode: "0755"

- name: Render index page from template
  ansible.builtin.template:
    src: index.html.j2
    dest: /var/www/rhce/index.html
    mode: "0644"

- name: Configure nginx on port 8096
  ansible.builtin.copy:
    dest: /etc/nginx/sites-available/rhce
    mode: "0644"
    content: |
      server {
          listen 8096;
          root /var/www/rhce;
          index index.html;
      }

- name: Enable rhce site
  ansible.builtin.file:
    src: /etc/nginx/sites-available/rhce
    dest: /etc/nginx/sites-enabled/rhce
    state: link

- name: Ensure nginx is running
  ansible.builtin.service:
    name: nginx
    state: restarted
    enabled: true
YAML

cat > "$DIR/site.yml" <<'YAML'
---
- name: Deploy RHCE Practice Webapp
  hosts: webservers
  become: true
  vars:
    app_banner: "RHCE Practice Passed"
  roles:
    - webapp
YAML

chown -R vagrant:vagrant "$DIR"
su - vagrant -c "cd $DIR && ansible-playbook site.yml"
