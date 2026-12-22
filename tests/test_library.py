"""Feature oracle: method/reuse.md's scoped approvals, retrieval and evidence lifecycle."""
import base64
import copy
import json

from designbrief import check, context, library, records
from designbrief.project import DesignBriefError
from tests.test_designbrief import ProjectCase, run


class LibraryTest(ProjectCase):
    def setUp(self):
        super().setUp()
        self.card = records.card(self.project, 'Star Platinum', 'attribute grouping', problem='Scan attributes')
        (self.root / 'meta').mkdir()
        (self.root / 'meta/roster.png').write_bytes(base64.b64decode(
            'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII='))
        (self.root / 'theme.css').write_text('label { color: black; }')
        (self.root / 'approval.md').write_text('Approved: label/value grouping only, not the panel.')
        self.consumer = records.screen(self.project, 'Stand roster')
        self.data = {
            'id': 'attributes-v1', 'status': 'candidate',
            'problem': 'Scan dense attributes while preserving label value relationships',
            'tags': ['stats', 'metadata', 'label value', 'dense information'],
            'relationship': 'Labels share an edge; values share another.',
            'applies': 'Detail panels with short labels', 'avoid': 'Long prose',
            'scope': 'Attribute grouping only', 'rationale': 'Inferred, unverified on another screen.',
            'decision': '',
            'evidence': [{'path': 'meta/roster.png', 'kind': 'current', 'scope': 'Illustration only',
                          'revision': 'stand-source-v1', 'recipe': 'Capture Star Platinum selected',
                          'state': 'Selected Stand', 'viewport': '1280x720'}],
            'implementation': ['theme.css'], 'dependencies': {'theme.css': ''},
            'consumers': [self.consumer],
        }

    def record(self, **changes):
        data = copy.deepcopy(self.data)
        data.update(changes)
        library.record(self.project, self.card, data)

    def test_problem_query_finds_pattern_without_screen_name_and_context_includes_it(self):
        self.record()
        pack = context.context(self.project, 'refactor metadata detail panel')
        self.assertIn('attributes-v1 [CANDIDATE]', pack)
        self.assertIn('meta/roster.png', pack)
        self.assertIn('No current approved pattern', pack)
        self.assertNotIn('attributes-v1', library.packet(self.project, 'sound volume'))

    def test_source_approval_does_not_promote_inferred_pattern(self):
        self.data['evidence'][0].update(kind='approved', approval='approval.md')
        self.record()
        text = library.packet(self.project, 'attributes')
        self.assertIn('[CANDIDATE]', text)
        self.assertIn('Image (approved)', text)
        self.assertIn('No current approved pattern', text)

    def test_context_keeps_evidence_visible_without_repeating_structured_records(self):
        self.record()
        brief = context.context(self.project, 'dense attributes')
        self.assertIn('Image (current): meta/roster.png', brief)
        self.assertIn('Scope: Attribute grouping only', brief)
        self.assertNotIn('# Reuse attributes-v1', brief)
        self.assertNotIn('Recover: Capture Star Platinum', brief)
        self.assertIn('Recover: Capture Star Platinum', library.packet(self.project, 'dense attributes'))

    def test_pattern_approval_requires_record_but_does_not_approve_current_image(self):
        with self.assertRaisesRegex(DesignBriefError, 'needs an explicit'):
            self.record(status='approved')
        self.record(status='approved', decision='approval.md')
        text = library.packet(self.project, 'attributes')
        self.assertIn('[APPROVED]', text)
        self.assertIn('Image (current)', text)
        self.assertIn('Attribute grouping only', text)

    def test_missing_or_replaced_image_is_a_gap_and_not_rendered_as_approved(self):
        self.record(status='approved', decision='approval.md')
        original = (self.root / self.card).read_bytes()
        for mode in ('changed', 'missing'):
            with self.subTest(mode=mode):
                if mode == 'changed':
                    (self.root / 'meta/roster.png').write_bytes(b'different pixels')
                else:
                    (self.root / 'meta/roster.png').unlink()
                text = library.packet(self.project, 'attributes')
                self.assertIn('[APPROVED / REVALIDATE]', text)
                self.assertIn(mode + ' image', text)
                self.assertNotIn('<img ', library.render_html(self.project, 'attributes'))
                self.assertEqual((self.root / self.card).read_bytes(), original)

    def test_shared_change_names_consumers_and_revalidation_without_rewriting_history(self):
        self.record()
        original = (self.root / self.card).read_bytes()
        (self.root / 'theme.css').write_text('label { color: blue; }')
        self.assertIn('changed dependency', '\n'.join(library.health(self.project)))
        code, output = run(['--root', str(self.root), 'affected', './theme.css'])
        self.assertEqual(code, 0)
        self.assertIn(self.consumer, output)
        self.assertIn('attributes-v1', output)
        self.assertEqual((self.root / self.card).read_bytes(), original)

    def test_rejected_treatment_is_visible_alongside_top_approved_match(self):
        self.record(status='approved', decision='approval.md')
        self.record(id='attributes-rejected', status='rejected', rationale='Cramped values obscure pairing')
        text = library.packet(self.project, 'attributes', limit=1)
        self.assertIn('[APPROVED]', text)
        self.assertIn('[REJECTED]', text)
        self.assertIn('Cramped values obscure pairing', text)

    def test_revalidation_appends_new_version_and_preserves_old_record(self):
        self.record()
        original = (self.root / self.card).read_text().rstrip()
        with self.assertRaisesRegex(DesignBriefError, 'id exists'):
            self.record()
        self.record(id='attributes-v2', status='approved', decision='approval.md', supersedes='attributes-v1')
        self.assertTrue((self.root / self.card).read_text().startswith(original))
        pack = library.packet(self.project, 'attributes')
        self.assertIn('attributes-v2', pack)
        self.assertNotIn('attributes-v1', pack)
        self.assertEqual(check.check_project(self.project), [])

    def test_html_pack_is_self_contained_escaped_and_does_not_overwrite(self):
        self.record(relationship='<script>alert("Stand")</script>')
        args = ['--root', str(self.root), 'library', 'attributes', '--html', 'meta/pack.html']
        self.assertEqual(run(args)[0], 0)
        rendered = (self.root / 'meta/pack.html').read_text()
        self.assertIn('data:image/png;base64,', rendered)
        self.assertIn('&lt;script&gt;', rendered)
        self.assertNotIn('<script>', rendered)
        self.assertEqual(run(args)[0], 2)

    def test_malformed_block_fails_check_and_cannot_disappear_from_retrieval(self):
        path = self.root / self.card
        with path.open('a') as stream:
            stream.write('\n```design-pattern\n{broken}\n```\n')
        self.assertTrue(any(self.card in p for p in check.check_project(self.project)))
        self.assertEqual(run(['--root', str(self.root), 'library', 'attributes'])[0], 2)

    def test_public_record_command_snapshots_hashes_and_rejects_path_escape(self):
        source = self.root / 'meta/input.json'
        source.write_text(json.dumps(self.data))
        code, text = run(['--root', str(self.root), 'record-pattern', self.card, '--data', 'meta/input.json'])
        self.assertEqual(code, 0, text)
        self.assertEqual(library.health(self.project), [])
        self.data['evidence'][0]['path'] = '../outside.png'
        source.write_text(json.dumps(self.data))
        code, text = run(['--root', str(self.root), 'record-pattern', self.card, '--data', 'meta/input.json'])
        self.assertEqual(code, 2)
        self.assertIn('leaves the project', text)

    def test_bad_metadata_cannot_claim_approval_or_hide_dependency_changes(self):
        cases = [({'status': 'approved', 'decision': 'absent.md'}, 'missing'),
                 ({'dependencies': {}}, 'dependencies'),
                 ({'tags': 'attributes'}, 'list'),
                 ({'implementation': ['missing.css']}, 'tracked dependencies'),
                 ({'supersedes': 'absent'}, 'current recorded pattern')]
        for changes, message in cases:
            with self.subTest(changes=changes), self.assertRaisesRegex(DesignBriefError, message):
                self.record(**changes)
