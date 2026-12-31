#!/usr/bin/env bash
# Reference solution for iac-opentofu-ansible.
set -euo pipefail

sed -i 's/default = "staging"/default = "production"/' /home/vagrant/iac/tofu/main.tf
sed -i 's/default = 9999/default = 8082/' /home/vagrant/iac/tofu/main.tf
sed -i 's/listen 8099;/listen {{ web_port }};/' /home/vagrant/iac/ansible/site.yml

su - vagrant -c 'cd /home/vagrant/iac/tofu && tofu init -input=false && tofu apply -auto-approve'
su - vagrant -c 'cd /home/vagrant/iac/ansible && ansible-playbook -i inventory.ini site.yml'
