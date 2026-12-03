"""Deployment control flow only. No SSH, Docker, DB, models or real credentials."""
import importlib.util
from pathlib import Path
import tempfile
import os
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('cerno_cd', Path(__file__).resolve().parents[1] / 'deploy.py')
cd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cd)


class DeploymentTests(unittest.TestCase):
    @unittest.skipIf(os.name == 'nt', 'POSIX permissions require Linux')
    def test_source_permissions_preserve_private_release_root(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            root.chmod(0o700)
            package = root / 'apps/api/app/ai'
            package.mkdir(parents=True)
            package.chmod(0o700)
            module = package / 'registry.py'
            module.write_text('# synthetic public source')
            marker = root / '.release-sha'
            marker.write_text('a'*40); marker.chmod(0o600)
            cd.normalize_source_permissions(root)
            self.assertEqual(package.stat().st_mode & 0o777, 0o755)
            self.assertEqual(module.stat().st_mode & 0o777, 0o644)
            self.assertEqual(root.stat().st_mode & 0o777, 0o700)
            self.assertEqual(marker.stat().st_mode & 0o777, 0o600)

    def test_command_allowlist(self):
        self.assertEqual(cd.parse_command('deploy ' + 'a'*40), 'a'*40)
        for value in ('bash', 'deploy main', 'deploy ' + 'a'*40 + '; id', '--bootstrap /opt/cerno', 'deploy ../x'):
            with self.assertRaises(cd.Failure): cd.parse_command(value)

    def test_config_only_changes_release_tag(self):
        with tempfile.TemporaryDirectory() as folder:
            old, new = Path(folder)/'old', Path(folder)/'new'
            old.write_text("RELEASE_TAG='old'\nPOSTGRES_PASSWORD='synthetic-only'\n")
            cd.tagged_config(old, new, 'a'*40)
            self.assertEqual(new.read_text(), "RELEASE_TAG='" + 'a'*40 + "'\nPOSTGRES_PASSWORD='synthetic-only'\n")
            self.assertEqual(old.read_text().splitlines()[0], "RELEASE_TAG='old'")

    def simulate(self, fail=None, same=True, revision_changed=False):
        old = dict(path='/old', env='/private/old.env', sha='a'*40)
        new = dict(path='/new', env='/private/new.env', sha='b'*40)
        state = dict(active=old, phase='idle')
        events = []
        def wrapper(release, *args):
            events.append((release['path'], args[0]))
            if release == new and args[0] == fail: raise cd.Failure('SYNTHETIC_FAILURE')
        with patch.object(cd, 'save'), patch.object(cd, 'emit'), \
             patch.object(cd, 'migration_digest', side_effect=['same', 'same' if same else 'different']), \
             patch.object(cd, 'wrapper', side_effect=wrapper), \
             patch.object(cd, 'compose') as compose, patch.object(cd, 'revision', side_effect=['revision_1', 'revision_2' if revision_changed else 'revision_1']), \
             patch.object(cd, 'ready') as ready, patch.object(cd, 'promote') as promote:
            if fail:
                with self.assertRaises(cd.Failure): cd.rollout(state, new)
            else: cd.rollout(state, new)
            return state, events, compose.call_args_list, ready.call_args_list, promote.call_args_list

    def test_build_failure_does_not_stop_current_application(self):
        state, events, commands, _, promotion = self.simulate(fail='build')
        self.assertEqual(state['active']['path'], '/old')
        self.assertEqual(state['phase'], 'idle')
        self.assertEqual(commands, [])
        self.assertEqual(promotion, [])

    def test_start_failure_rolls_back_only_unchanged_schema(self):
        state, events, _, _, promotion = self.simulate(fail='start')
        self.assertIn(('/old', 'start'), events)
        self.assertEqual(state['phase'], 'idle')
        self.assertEqual(promotion[-1].args[0]['path'], '/old')

    def test_changed_migrations_require_operator(self):
        state, events, _, _, promotion = self.simulate(fail='start', same=False)
        self.assertEqual(state['phase'], 'blocked')
        self.assertNotIn(('/old', 'start'), events)
        self.assertEqual(promotion, [])

    def test_changed_db_revision_requires_operator(self):
        state, events, _, _, promotion = self.simulate(fail='start', revision_changed=True)
        self.assertEqual(state['phase'], 'blocked')
        self.assertNotIn(('/old', 'start'), events)
        self.assertEqual(promotion, [])

    def test_success_backs_up_before_start_and_promotes(self):
        state, events, _, checks, promotion = self.simulate()
        self.assertLess(events.index(('/old','backup')), events.index(('/new','start')))
        self.assertEqual(state['active']['path'], '/new')
        self.assertEqual(state['previous']['path'], '/old')
        self.assertEqual(checks[-1].args[0]['path'], '/new')
        self.assertEqual(promotion[-1].args[0]['path'], '/new')


if __name__ == '__main__': unittest.main()
