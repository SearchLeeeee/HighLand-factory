from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


def test_coordinator_no_fallback():
    for folder in ('skills', 'packs'):
        for path in (ROOT / folder).glob('*/SKILL.md'):
            body = path.read_text(encoding='utf-8').lower()
            for fallback in ('if the main agent is also the implementer',
                             'kept in the main thread', 'or do the work in the main session',
                             'run the slices sequentially in the main session',
                             'the coordinator commits verified'):
                assert fallback not in body, path
    for skill in ('feature-orchestrator', 'initiative-merge', 'wiki-merge', 'refactor', 'quick-change'):
        path = ROOT / 'skills' / ('hl-' + skill) / 'SKILL.md'
        assert 'only coordinates, audits and dispatches' in path.read_text(encoding='utf-8')


def test_entry_contracts_share_role_boundary():
    for layout in ('workspace', 'workspace-v2'):
        for client in ('AGENTS', 'CLAUDE'):
            path = ROOT / 'templates' / layout / (client + '.md.tmpl')
            text = path.read_text(encoding='utf-8')
            assert '实现阶段主会话只负责编排、审核和调度' in text
            assert '暂停受影响部分' in text
