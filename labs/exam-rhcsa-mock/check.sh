#!/usr/bin/env bash
# Auto-grader for RHCSA Practice Lab.
set -uo pipefail

results='[]'
add() {
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}

# 1. User sarah in sysadmins + sudoers drop-in
if id sarah >/dev/null 2>&1 && id -nG sarah | grep -qw sysadmins && [ -f /etc/sudoers.d/sarah ] && visudo -cf /etc/sudoers.d/sarah >/dev/null 2>&1; then
  add "User sarah, group sysadmins & sudoers" true "sarah is in sysadmins with a valid /etc/sudoers.d/sarah file." ""
else
  add "User sarah, group sysadmins & sudoers" false "Missing user sarah, sysadmins group, or valid /etc/sudoers.d/sarah." \
    "Create group sysadmins, user sarah (-G sysadmins), and /etc/sudoers.d/sarah (chmod 440)."
fi

# 2. Collaborative SGID directory /srv/collab (2770, group sysadmins)
mode=$(stat -c '%a' /srv/collab 2>/dev/null || echo "")
grp=$(stat -c '%G' /srv/collab 2>/dev/null || echo "")
if [ "$mode" = "2770" ] && [ "$grp" = "sysadmins" ]; then
  add "SGID collaborative directory /srv/collab" true "/srv/collab has mode 2770 and group sysadmins." ""
else
  add "SGID collaborative directory /srv/collab" false "mode=${mode:-missing}, group=${grp:-missing} (expected 2770, sysadmins)." \
    "Run: sudo mkdir -p /srv/collab && sudo chgrp sysadmins /srv/collab && sudo chmod 2770 /srv/collab"
fi

# 3. Persistent 256M swap file /swapfile-rhcsa
if swapon --show=NAME --noheadings 2>/dev/null | grep -qx '/swapfile-rhcsa' && grep -Eq '^\s*/swapfile-rhcsa\s+' /etc/fstab; then
  add "Persistent swap /swapfile-rhcsa" true "/swapfile-rhcsa is active and configured in /etc/fstab." ""
else
  add "Persistent swap /swapfile-rhcsa" false "/swapfile-rhcsa is not active or missing from /etc/fstab." \
    "Create 256M /swapfile-rhcsa (chmod 600, mkswap, swapon) and add it to /etc/fstab."
fi

# 4. systemd service rhcsa-web active & enabled + port 8095 allowed & responding
if systemctl is-active --quiet rhcsa-web && systemctl is-enabled --quiet rhcsa-web && ufw status | grep -Eq '8095(/tcp)?\s+ALLOW' && curl -sf --max-time 3 http://127.0.0.1:8095/ >/dev/null 2>&1; then
  add "systemd rhcsa-web + UFW 8095" true "rhcsa-web.service is active/enabled, UFW allows 8095, and HTTP responds." ""
else
  add "systemd rhcsa-web + UFW 8095" false "rhcsa-web.service not active/enabled, UFW blocks 8095, or HTTP not answering." \
    "Create /etc/systemd/system/rhcsa-web.service serving port 8095, enable --now, and sudo ufw allow 8095/tcp."
fi

# 5. Archive /root/etc-hosts.tar.gz contains hosts
if [ -f /root/etc-hosts.tar.gz ] && tar -tzf /root/etc-hosts.tar.gz 2>/dev/null | grep -q 'hosts'; then
  add "Archive /root/etc-hosts.tar.gz" true "Verified hosts inside /root/etc-hosts.tar.gz." ""
else
  add "Archive /root/etc-hosts.tar.gz" false "Missing /root/etc-hosts.tar.gz or does not contain hosts." \
    "Run: sudo tar -czf /root/etc-hosts.tar.gz /etc/hosts"
fi

jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
