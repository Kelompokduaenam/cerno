#!/usr/bin/env bash
# Run once as an administrator, after reviewing the source on the VM.
set -euo pipefail
umask 077
[[ "$EUID" = 0 && $# = 1 && -f "$1" ]] || { echo 'Usage: sudo bash deploy/linux/cicd/install.sh /path/to/deploy-key.pub'; exit 2; }
source_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ssh-keygen -lf "$1" >/dev/null
install -d -m 0755 -o root -g root /usr/local/lib/cerno-cd
install -m 0644 -o root -g root "$source_dir/deploy.py" /usr/local/lib/cerno-cd/deploy.py
cat > /usr/local/sbin/cerno-deploy <<'SH'
#!/bin/sh
exec /usr/bin/python3 /usr/local/lib/cerno-cd/deploy.py "$@"
SH
chown root:root /usr/local/sbin/cerno-deploy
chmod 0755 /usr/local/sbin/cerno-deploy
sudoers="$(mktemp)"
trap 'rm -f -- "$sudoers"' EXIT
printf '%s\n' 'cerno ALL=(root) NOPASSWD: /usr/local/sbin/cerno-deploy *' > "$sudoers"
visudo -cf "$sudoers"
install -m 0440 -o root -g root "$sudoers" /etc/sudoers.d/cerno-cd
if [[ ! -f /var/lib/cerno-deploy/state.json ]]; then
    /usr/local/sbin/cerno-deploy --bootstrap /opt/cerno
fi
# Append only this key with forced command. Preserve all existing login keys.
python3 - "$1" <<'PY'
import base64, os, pathlib, pwd, re, sys
key = pathlib.Path(sys.argv[1]).read_text().strip()
if not re.fullmatch(r'(ssh-ed25519|ssh-rsa) [A-Za-z0-9+/=]+(?: [^\r\n]+)?', key):
    raise SystemExit('Expected one public key without authorized_keys options.')
account = pwd.getpwnam('cerno')
directory = pathlib.Path(account.pw_dir) / '.ssh'
if directory.is_symlink(): raise SystemExit('Unexpected .ssh symlink')
directory.mkdir(mode=0o700, exist_ok=True)
os.chown(directory, account.pw_uid, account.pw_gid)
directory.chmod(0o700)
target = directory / 'authorized_keys'
if target.is_symlink(): raise SystemExit('Unexpected authorized_keys symlink')
content = target.read_text() if target.exists() else ''
# Reject accidental reuse of the interactive login key: it must remain independent.
blob = key.split()[1]
for line in content.splitlines():
    if blob in line.split():
        if line.startswith('restrict,command='):
            print('Deployment public key already installed.'); sys.exit(0)
        raise SystemExit('Use a NEW deployment key, not an existing login key.')
command = 'sudo -n /usr/local/sbin/cerno-deploy "$SSH_ORIGINAL_COMMAND"'
prefix = 'restrict,command="' + command.replace('"', '\\"') + '" '
with target.open('a') as stream:
    if content and not content.endswith('\n'): stream.write('\n')
    stream.write(prefix + key + '\n')
os.chown(target, account.pw_uid, account.pw_gid)
target.chmod(0o600)
print('Restricted deployment key installed; interactive login keys preserved.')
PY
