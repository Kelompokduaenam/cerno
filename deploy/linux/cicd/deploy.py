#!/usr/bin/python3
"""Root-owned restricted deployment handler. Standard library only; no model/data access."""
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import time

STATE = Path('/var/lib/cerno-deploy')
RELEASES = Path('/opt/cerno-releases')
CONFIG = Path('/srv/cerno-private/deploy.env')
BACKUPS = Path('/srv/cerno-private/backups/auto-deploys')
REPO = 'https://github.com/Kelompokduaenam/cerno.git'
CACHE = STATE / 'repo.git'
SHA = re.compile(r'[0-9a-f]{40}\Z')
SOURCES = ['.dockerignore', 'apps/api/app', 'apps/api/migrations',
           'apps/api/alembic.ini', 'apps/api/requirements-ai.txt',
           'apps/frontend/src', 'apps/frontend/public', 'apps/frontend/package.json',
           'apps/frontend/package-lock.json', 'apps/frontend/tsconfig.json',
           'apps/frontend/vite.config.ts', 'apps/frontend/index.html', 'deploy/linux']


class Failure(Exception):
    pass


def emit(message):
    print(message, flush=True)


def run(args, cwd=None, timeout=1200):
    """Never expose child output through SSH; private diagnostics are bounded."""
    result = subprocess.run([str(a) for a in args], cwd=cwd, capture_output=True,
                            timeout=timeout, env={**os.environ, 'GIT_TERMINAL_PROMPT': '0'})
    output = result.stdout + result.stderr
    log = STATE / 'last-command.log'
    previous = log.read_bytes() if log.exists() else b''
    log.write_bytes((previous + output)[-2_000_000:])
    log.chmod(0o600)
    if result.returncode:
        raise Failure('COMMAND_FAILED')
    return result.stdout.decode('utf8', errors='replace').strip()


def save(state):
    temp = STATE / 'state.json.tmp'
    temp.write_text(json.dumps(state, indent=2), encoding='utf8')
    temp.chmod(0o600)
    os.replace(temp, STATE / 'state.json')


def load():
    return json.loads((STATE / 'state.json').read_text(encoding='utf8'))


def env_value(path, key):
    for line in Path(path).read_text(encoding='utf8').splitlines():
        if line.startswith(key + '='):
            return line.split('=', 1)[1].strip().strip("'\"")
    raise Failure('CONFIG_INVALID')


def tagged_config(source, destination, sha):
    content = Path(source).read_text(encoding='utf8')
    content, count = re.subn(r'^RELEASE_TAG=.*$', f"RELEASE_TAG='{sha}'", content, flags=re.M)
    if count != 1:
        raise Failure('CONFIG_INVALID')
    destination.write_text(content, encoding='utf8')
    destination.chmod(0o600)


def compose(release, *args):
    return run(['docker', 'compose', '--project-name', 'cerno-staging', '--env-file', release['env'],
                '-f', str(Path(release['path']) / 'deploy/linux/compose.yml'),
                '-f', str(Path(release['path']) / 'deploy/linux/compose.https.yml'), *args])


def wrapper(release, *args):
    return run(['bash', str(Path(release['path']) / 'deploy/linux/cerno.sh'),
                release['env'], 'https', *args], cwd=release['path'])


def revision(release):
    value = compose(release, 'exec', '-T', 'db', 'psql', '-U', 'cerno', '-d', 'cerno',
                    '-Atc', 'SELECT version_num FROM alembic_version ORDER BY version_num')
    if not value or not re.fullmatch(r'[a-zA-Z0-9_\n-]+', value):
        raise Failure('DB_REVISION_UNKNOWN')
    return value


def migration_digest(path):
    digest = hashlib.sha256()
    for file in sorted((Path(path) / 'apps/api/migrations').rglob('*')):
        if file.is_file() and '__pycache__' not in file.parts and file.suffix in {'.py', '.mako'}:
            digest.update(str(file.relative_to(Path(path))).replace('\\', '/').encode())
            digest.update(file.read_bytes())
    return digest.hexdigest()


def ready(release):
    statuses = compose(release, 'ps', '--format', '{{.Service}} {{.State}} {{.Health}}')
    lines = {line.split()[0]: line.split()[1:] for line in statuses.splitlines() if line.split()}
    for service in ('api', 'db', 'worker', 'cleanup', 'web'):
        if not lines.get(service) or lines[service][0] != 'running':
            raise Failure('SERVICE_NOT_RUNNING')
    if 'healthy' not in lines['api'] or 'healthy' not in lines['db']:
        raise Failure('SERVICE_NOT_HEALTHY')
    origin = env_value(release['env'], 'PUBLIC_ORIGIN')
    if origin != 'https://cerno-kelompok26.japanwest.cloudapp.azure.com':
        raise Failure('ORIGIN_MISMATCH')
    run(['curl', '--fail', '--silent', '--show-error', '--connect-timeout', '10',
         '--max-time', '20', '--retry', '5', '--retry-all-errors', '--retry-delay', '5',
         origin + '/healthz'], timeout=180)


def prepare(sha):
    if not CACHE.exists():
        run(['git', 'init', '--bare', CACHE])
        run(['git', '--git-dir', CACHE, 'remote', 'add', 'origin', REPO])
    run(['git', '--git-dir', CACHE, 'fetch', '--depth=2', '--no-tags', 'origin', 'main'])
    head = run(['git', '--git-dir', CACHE, 'rev-parse', 'FETCH_HEAD'])
    if head != sha:
        return None
    target = RELEASES / sha
    if target.exists():
        # Release paths are never overwritten: retry uses verified source content.
        if not (target / '.release-sha').is_file() or (target / '.release-sha').read_text() != sha:
            raise Failure('RELEASE_CONFLICT')
    else:
        target.mkdir(mode=0o700)
        archive = STATE / 'source.tar'
        try:
            run(['git', '--git-dir', CACHE, 'archive', '--format=tar', '-o', archive, sha, *SOURCES])
            with tarfile.open(archive) as tar:
                # data filter rejects traversal, external links and special files.
                tar.extractall(target, filter='data')
            (target / '.release-sha').write_text(sha)
        except Exception:
            shutil.rmtree(target)
            raise
        finally:
            archive.unlink(missing_ok=True)
    normalize_source_permissions(target)
    return {'sha': sha, 'path': str(target), 'env': str(STATE / f'{sha}.env'), 'tag': sha}


def normalize_source_permissions(target):
    """Public source only: data-filter directories inherit the handler's 077 umask.

    Docker COPY preserves these modes, preventing non-root API/migration imports.
    Keep the release root private and never follow links or touch runtime secrets.
    Also repair cached releases on retry, not just newly extracted archives.
    """
    for path in target.rglob('*'):
        if path.is_symlink() or path.name == '.release-sha':
            continue
        if path.is_dir():
            path.chmod(0o755)
        elif path.is_file():
            path.chmod(0o755 if path.stat().st_mode & 0o100 else 0o644)


def promote(release):
    temporary = CONFIG.with_name('deploy.env.next')
    shutil.copyfile(release['env'], temporary)
    temporary.chmod(0o600)
    os.replace(temporary, CONFIG)


def rollout(state, candidate):
    old = state['active']
    touched = False
    before = None
    same_migrations = migration_digest(old['path']) == migration_digest(candidate['path'])
    state.update(phase='preparing', candidate=candidate)
    save(state)
    try:
        emit('Checking configuration and building images; current application remains running.')
        wrapper(candidate, 'check')
        wrapper(candidate, 'build')
        compose(candidate, 'run', '--rm', '--no-deps', 'api', 'python', '/app/verify_models.py')
        before = revision(old)
        state['phase'] = 'switching'
        save(state)
        touched = True
        compose(old, 'stop', 'web', 'api', 'worker', 'cleanup')
        backup = BACKUPS / f"{int(time.time())}-{candidate['sha']}.dump"
        wrapper(old, 'backup', backup)
        wrapper(candidate, 'start')
        ready(candidate)
        promote(candidate)
        state.update(active=candidate, previous=old, phase='idle', candidate=None)
        save(state)
        emit('Deployment healthy: ' + candidate['sha'])
    except Exception:
        emit('Deployment failed; child output is retained privately on the VM.')
        if touched:
            try:
                allowed = same_migrations and before is not None and revision(old) == before
                if not allowed:
                    raise Failure('SCHEMA_REQUIRES_OPERATOR')
                emit('Schema unchanged: restoring previous application release.')
                compose(candidate, 'stop', 'web', 'api', 'worker', 'cleanup')
                wrapper(old, 'start')
                ready(old)
                promote(old)
                state.update(phase='idle', candidate=None)
                save(state)
            except Exception:
                # Fail closed: do not expose a partially migrated/new application.
                with contextlib.suppress(Exception):
                    compose(candidate, 'stop', 'web', 'api', 'worker', 'cleanup')
                state['phase'] = 'blocked'
                save(state)
                emit('Operator recovery required. No automatic DB restore/downgrade performed.')
                raise Failure('OPERATOR_REQUIRED') from None
        else:
            state.update(phase='idle', candidate=None)
            save(state)
        raise Failure('DEPLOY_FAILED') from None


def prune(state):
    keep = {state['active']['sha'], (state.get('previous') or {}).get('sha')}
    for path in RELEASES.iterdir():
        if not SHA.fullmatch(path.name) or path.name in keep or path.is_symlink():
            continue
        if not (path / '.release-sha').is_file() or (path / '.release-sha').read_text() != path.name:
            continue
        for image in ('cerno-api', 'cerno-web'):
            # Never --force: running containers/images outside this release remain safe.
            with contextlib.suppress(Failure):
                run(['docker', 'image', 'rm', f'{image}:{path.name}'])
        shutil.rmtree(path)
        (STATE / f'{path.name}.env').unlink(missing_ok=True)
    backups = sorted(BACKUPS.glob('*-*.dump'), key=lambda p: p.stat().st_mtime, reverse=True)
    for backup in backups[3:]:
        if re.fullmatch(r'\d+-[0-9a-f]{40}\.dump', backup.name) and not backup.is_symlink():
            backup.unlink()


def bootstrap(path):
    if (STATE / 'state.json').exists():
        raise Failure('ALREADY_INITIALIZED')
    path = Path(path).resolve()
    if path != Path('/opt/cerno'):
        raise Failure('INVALID_BASELINE_PATH')
    sha = run(['git', '-c', 'safe.directory=/opt/cerno', '-C', path, 'rev-parse', 'HEAD'])
    if not SHA.fullmatch(sha):
        raise Failure('INVALID_BASELINE_SHA')
    env = STATE / 'baseline.env'
    shutil.copyfile(CONFIG, env); env.chmod(0o600)
    baseline = {'sha': sha, 'path': str(path), 'env': str(env), 'tag': env_value(env, 'RELEASE_TAG')}
    ready(baseline)
    save(dict(active=baseline, previous=None, phase='idle', candidate=None))
    emit('Existing application registered as baseline; no rebuild/restart.')


def adopt(path, env):
    """Administrator-only recovery; SSH forced command cannot reach this argument form."""
    path = Path(path).resolve()
    env = Path(env).resolve()
    if path == Path('/opt/cerno'):
        sha = run(['git', '-c', 'safe.directory=/opt/cerno', '-C', path, 'rev-parse', 'HEAD'])
    elif path.parent == RELEASES and SHA.fullmatch(path.name):
        sha = (path / '.release-sha').read_text()
        if sha != path.name:
            raise Failure('INVALID_RELEASE')
    else:
        raise Failure('INVALID_RELEASE')
    if env != CONFIG and env.parent != STATE:
        raise Failure('INVALID_CONFIG_PATH')
    if not SHA.fullmatch(sha):
        raise Failure('INVALID_RELEASE')
    selected = {'sha': sha, 'path': str(path), 'env': str(env), 'tag': env_value(env, 'RELEASE_TAG')}
    ready(selected)
    snapshot = STATE / f'recovered-{int(time.time())}.env'
    shutil.copyfile(env, snapshot); snapshot.chmod(0o600)
    selected['env'] = str(snapshot)
    state = load()
    shutil.copyfile(STATE / 'state.json', STATE / f'state-before-recovery-{int(time.time())}.json')
    promote(selected)
    state.update(active=selected, previous=state['active'], candidate=None, phase='idle')
    save(state)
    emit('Verified running release adopted; deployment lock cleared.')


def parse_command(value):
    if not re.fullmatch(r'deploy [0-9a-f]{40}', value):
        raise Failure('INVALID_COMMAND')
    return value.split()[1]


def main():
    if os.geteuid() != 0:
        raise Failure('ROOT_REQUIRED')
    os.umask(0o077)
    # Fixed PATH; no shell/eval or caller-supplied Git/Docker configuration.
    os.environ.clear()
    os.environ.update(PATH='/usr/sbin:/usr/bin:/sbin:/bin', HOME='/root', LANG='C.UTF-8')
    import fcntl
    for directory in (STATE, RELEASES, BACKUPS):
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (STATE / 'deploy.lock').open('w') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Failure('DEPLOY_BUSY') from None
        if sys.argv[1:] == ['--bootstrap', '/opt/cerno']:
            bootstrap('/opt/cerno')
            return
        if len(sys.argv) == 4 and sys.argv[1] == '--adopt':
            adopt(sys.argv[2], sys.argv[3])
            return
        if len(sys.argv) != 2:
            raise Failure('INVALID_COMMAND')
        sha = parse_command(sys.argv[1])
        state = load()
        if state['phase'] not in ('idle', 'preparing'):
            raise Failure('OPERATOR_REQUIRED')
        candidate = prepare(sha)
        if candidate is None:
            emit('Skipped: requested commit is no longer main HEAD.')
            return
        if state['active']['sha'] == sha:
            ready(state['active'])
            emit('Requested release already active and healthy.')
            return
        tagged_config(state['active']['env'], Path(candidate['env']), sha)
        rollout(state, candidate)
        try:
            prune(state)
        except Exception:
            emit('Deployment healthy; retention cleanup needs operator attention.')


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        emit(str(error) if isinstance(error, Failure) else 'DEPLOYMENT_ERROR: inspect private VM diagnostics/state.')
        sys.exit(1)
