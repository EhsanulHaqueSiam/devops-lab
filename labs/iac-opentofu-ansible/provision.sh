#!/usr/bin/env bash
# Provision Stage 4 lab: OpenTofu + Ansible.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

echo "==> Installing Ansible, curl, jq, unzip"
apt-get update -y
apt-get install -y ansible curl jq unzip

echo "==> Installing OpenTofu"
if ! command -v tofu >/dev/null 2>&1; then
  curl -fsSL https://get.opentofu.org/install-opentofu.sh -o /tmp/install-opentofu.sh
  chmod +x /tmp/install-opentofu.sh
  /tmp/install-opentofu.sh --install-method deb
  rm -f /tmp/install-opentofu.sh
fi

rm -rf /home/vagrant/iac
mkdir -p /home/vagrant/iac/tofu /home/vagrant/iac/ansible

cat > /home/vagrant/iac/tofu/main.tf <<'TF'
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
  }
}

variable "environment" {
  type    = string
  # Fault 1: should be "production"
  default = "staging"
}

variable "app_port" {
  type    = number
  # Fault 2: should be 8082
  default = 9999
}

resource "local_file" "app_meta" {
  filename = "/home/vagrant/iac/generated/app.json"
  content = jsonencode({
    environment = var.environment
    port        = var.app_port
    managed_by  = "opentofu"
  })
}
TF

cat > /home/vagrant/iac/ansible/inventory.ini <<'INV'
[web]
localhost ansible_connection=local
INV

cat > /home/vagrant/iac/ansible/site.yml <<'YAML'
---
- name: Configure DevLab web server
  hosts: web
  become: true
  vars:
    web_port: 8082
    web_root: /var/www/devlab
  tasks:
    - name: Install nginx
      ansible.builtin.apt:
        name: nginx
        state: present
        update_cache: true

    - name: Ensure webroot exists
      ansible.builtin.file:
        path: "{{ web_root }}"
        state: directory
        mode: "0755"

    - name: Copy OpenTofu-generated metadata into webroot
      ansible.builtin.copy:
        src: /home/vagrant/iac/generated/app.json
        dest: "{{ web_root }}/index.json"
        remote_src: true
        mode: "0644"

    - name: Configure nginx site
      ansible.builtin.copy:
        dest: /etc/nginx/sites-available/devlab
        mode: "0644"
        content: |
          server {
              # Fault 3: listening on wrong port (8099 instead of {{ web_port }})
              listen 8099;
              root {{ web_root }};
              location / {
                  default_type application/json;
                  try_files /index.json =404;
              }
          }

    - name: Enable devlab site
      ansible.builtin.file:
        src: /etc/nginx/sites-available/devlab
        dest: /etc/nginx/sites-enabled/devlab
        state: link

    - name: Restart nginx
      ansible.builtin.service:
        name: nginx
        state: restarted
        enabled: true
YAML

chown -R vagrant:vagrant /home/vagrant/iac

cat > /etc/motd <<'EOF'

  DevOps Lab: OpenTofu + Ansible
  ------------------------------
  1. Fix ~/iac/tofu/main.tf and run `tofu init && tofu apply`.
  2. Fix ~/iac/ansible/site.yml and run `ansible-playbook -i inventory.ini site.yml`.
  3. Verify `curl http://localhost:8082/` and press Check.

EOF
echo "==> Provisioning complete"
