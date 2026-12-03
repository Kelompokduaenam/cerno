"""Deployment readiness only: load frozen artifacts, without dataset or prediction."""
from app.ai.registry import registry

registry.load()
ready = registry.mode == 'final' and all(
    registry.entries.get(task, {}).get('status') == 'ready' for task in ('text', 'url')
)
if not ready:
    for task in ('text', 'url'):
        print(task, registry.entries.get(task, {}).get('code', 'NOT_READY'))
    raise SystemExit(1)
print('Final model runtime ready; no dataset evaluated.')
