import datetime

from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User

from .models import Account, DigestRecipient, MeetingNote, SentEmail, StageProgress, Task, TimelineEvent, normalize_domain
from .stages import STAGE_WEIGHTS


class Base(TestCase):
    def setUp(self):
        User.objects.create_user('a@b.co', 'pw-12345-xyz')
        self.client.login(username='a@b.co', password='pw-12345-xyz')
        self.account = Account.objects.create(name='OneSource', domain='onesource.com')

    def finish_demo(self, account=None):
        """Step 8, Demo, done: from here the account page shows the JTBD and Pilot tabs."""
        StageProgress.objects.filter(account=account or self.account, stage=8).update(done=True)


class DashboardTests(Base):
    def setUp(self):
        super().setUp()
        self.url = reverse('pipeline:dashboard')
        self.account.delete()

    def test_empty_state(self):
        self.assertContains(self.client.get(self.url), 'No Accounts Yet in Pipeline')

    def test_add_account_normalizes_domain_and_opens_thesis(self):
        r = self.client.post(self.url, {'name': ' Acme ', 'domain': 'https://www.Acme.com/about'})
        a = Account.objects.get()
        self.assertRedirects(r, reverse('pipeline:account_detail', args=[a.pk]))
        self.assertEqual((a.name, a.domain, a.score), ('Acme', 'acme.com', 0))
        self.assertEqual(a.stage_progress.count(), 12)
        self.assertNotContains(self.client.get(self.url), 'No Accounts Yet')

    def test_invalid_and_duplicate_domain(self):
        r = self.client.post(self.url, {'name': 'X', 'domain': 'not a domain'})
        self.assertContains(r, 'Enter a valid domain')
        Account.objects.create(name='A', domain='acme.com')
        r = self.client.post(self.url, {'name': 'B', 'domain': 'www.acme.com'})
        self.assertContains(r, 'already in the pipeline')

    def test_normalize(self):
        self.assertEqual(normalize_domain('HTTP://Foo.io/x?y=1'), 'foo.io')

    def test_gantt_shows_done_steps(self):
        a = Account.objects.create(name='N', domain='n.io')
        a.stage_progress.filter(stage__in=[1, 2, 3, 8]).update(done=True)
        cells = a.gantt_cells()
        states = [c['state'] for c in cells]
        self.assertEqual(states[:3], ['done', 'done', 'done'])
        self.assertEqual(states[7], 'now')
        self.assertIsNone(states[3])


class ScoreTests(Base):
    def test_weights_total_100(self):
        self.assertEqual(sum(STAGE_WEIGHTS.values()), 100)

    def test_onesource_example_is_25(self):
        self.account.stage_progress.filter(stage__in=[1, 2, 3, 8]).update(done=True)
        acct = Account.objects.get(pk=self.account.pk)
        self.assertEqual(acct.score, 25)
        self.assertEqual(acct.furthest_stage_name, 'Demo')

    def test_all_done_is_100(self):
        for p in self.account.stage_progress.all():
            p.done = True
            p.save()
        self.assertEqual(Account.objects.get(pk=self.account.pk).score, 100)


class ThesisTests(Base):
    def post(self, url, data):
        return self.client.post(url, data)

    def test_detail_renders(self):
        r = self.client.get(reverse('pipeline:account_detail', args=[self.account.pk]))
        self.assertContains(r, 'Buying thesis')
        self.assertContains(r, 'Sections of this account')
        self.assertNotContains(r, 'Tasks and next actions')

    def test_edit_company_overview_profile_icp(self):
        pk = self.account.pk
        for section, data in [
            ('company', {'name': 'OneSource Ltd', 'domain': 'onesource.com', 'deal_value': '$15K'}),
            ('overview', {'what_they_do': 'CDMO', 'what_they_service': 'Outsourcing', 'who_they_service': 'Biotechs'}),
            ('profile', {'modality': 'Biologics', 'therapeutic_focus': '', 'trial_phase': 'Ph2', 'geography': 'NA'}),
            ('icp', {'icp': 'Biotechs\nPharma', 'icp_source': 'Sep 21 call'}),
        ]:
            r = self.post(reverse('pipeline:edit_section', args=[pk, section]), data)
            self.assertEqual(r.status_code, 200, section)
        a = Account.objects.get(pk=pk)
        self.assertEqual((a.name, a.deal_value, a.modality, a.icp_source), ('OneSource Ltd', '$15K', 'Biologics', 'Sep 21 call'))
        r = self.client.get(reverse('pipeline:account_detail', args=[pk]))
        self.assertContains(r, '<li>Pharma</li>')

    def test_company_domain_can_keep_own_domain_but_not_clash(self):
        Account.objects.create(name='Other', domain='other.io')
        url = reverse('pipeline:edit_section', args=[self.account.pk, 'company'])
        self.assertEqual(self.post(url, {'name': 'X', 'domain': 'onesource.com'}).status_code, 200)
        self.assertEqual(self.post(url, {'name': 'X', 'domain': 'other.io'}).status_code, 400)

    def test_step_is_done_only_when_all_criteria_are_met(self):
        from .stages import CRITERIA
        url = reverse('pipeline:stage_edit', args=[self.account.pk, 4])
        keys = [k for k, _ in CRITERIA[4]]
        partial = {f'c_{k}': 'on' for k in keys[:-1]}
        partial['why'] = 'evidence'
        self.assertEqual(self.post(url, partial).status_code, 200)
        a = Account.objects.get(pk=self.account.pk)
        self.assertEqual(a.score, 0)
        row = [r for r in a.stage_rows() if r['num'] == 4][0]
        self.assertEqual((row['met'], row['total'], row['done']), (len(keys) - 1, len(keys), False))
        self.assertEqual(a.gantt_cells()[3]['state'], 'part')
        self.assertEqual(self.post(url, {f'c_{k}': 'on' for k in keys}).status_code, 200)
        a = Account.objects.get(pk=self.account.pk)
        self.assertEqual(a.score, 5)
        self.assertEqual(a.gantt_cells()[3]['state'], 'now')
        self.post(url, {f'c_{keys[0]}': 'on'})  # untick two criteria: done again becomes false
        self.assertEqual(Account.objects.get(pk=self.account.pk).score, 0)

    def test_meeting_parts_events_emails(self):
        pk = self.account.pk
        self.post(reverse('pipeline:item_new', args=[pk, 'meeting']), {'title': 'Sep 21 call', 'held_on': '2026-09-21'})
        m = MeetingNote.objects.get()
        r = self.post(reverse('pipeline:meeting_part', args=[pk, m.pk, 'who']), {'who': 'Jyoti\nSuneel'})
        self.assertEqual(r.status_code, 200)
        m.refresh_from_db()
        self.assertEqual(m.who, 'Jyoti\nSuneel')
        self.assertEqual(self.post(reverse('pipeline:meeting_part', args=[pk, m.pk, 'nope']), {}).status_code, 404)
        self.post(reverse('pipeline:item_new', args=[pk, 'event']), {'date': '2026-09-21', 'kind': 'call', 'text': 'Walkthrough'})
        self.post(reverse('pipeline:item_new', args=[pk, 'email']),
                  {'sent_on': '2026-09-29', 'subject': 'Recap', 'recipients': 'To: Jyoti', 'body': 'Hi team'})
        self.assertEqual((TimelineEvent.objects.count(), SentEmail.objects.count()), (1, 1))
        r = self.client.get(reverse('pipeline:account_detail', args=[pk]))
        for text in ('Sep 21 call', 'Walkthrough', 'Recap', 'Jyoti'):
            self.assertContains(r, text)

    def test_login_required(self):
        self.client.logout()
        r = self.client.get(reverse('pipeline:account_detail', args=[self.account.pk]))
        self.assertEqual(r.status_code, 302)


class SnapshotTests(TestCase):
    def setUp(self):
        from accounts.models import User
        self.user = User.objects.create_user(email='t@lunartree.bio', password='x-pass-123')
        self.client.force_login(self.user)
        self.a = Account.objects.create(name='Acme', domain='acme.com')

    def tick(self, *nums):
        from .stages import CRITERIA
        for p in self.a.stage_progress.filter(stage__in=nums):
            p.done, p.criteria = True, [k for k, _ in CRITERIA[p.stage]]
            p.save()

    def test_schedule_runs_open_steps_in_order_and_flags_gaps(self):
        import datetime as dt
        from .stages import STAGE_DAYS
        self.tick(1, 2, 3, 8)
        today = dt.date(2026, 10, 20)
        s = {r['num']: r for r in self.a.schedule(today)}
        self.assertTrue(s[1]['done'] and s[8]['done'])
        self.assertTrue(s[4]['gap'] and s[7]['gap'])
        self.assertEqual(s[4]['date'], today + dt.timedelta(days=STAGE_DAYS[4]))
        self.assertEqual(s[9]['date'], today + dt.timedelta(days=STAGE_DAYS[9]))
        self.assertEqual(s[10]['date'], s[9]['date'] + dt.timedelta(days=STAGE_DAYS[10]))
        self.assertEqual(self.a.next_stage['num'], 9)

    def test_target_date_overrides_and_moves_later_steps(self):
        import datetime as dt
        from .stages import STAGE_DAYS
        self.tick(1, 2, 3)
        self.a.stage_progress.filter(stage=5).update(target_date=dt.date(2027, 1, 10))
        s = {r['num']: r for r in self.a.schedule(dt.date(2026, 10, 20))}
        self.assertEqual(s[5]['date'], dt.date(2027, 1, 10))
        self.assertTrue(s[5]['override'])
        self.assertEqual(s[6]['date'], dt.date(2027, 1, 10) + dt.timedelta(days=STAGE_DAYS[6]))

    def test_path_updates_with_stages(self):
        self.assertEqual(self.a.path_pct, 0)
        self.tick(1, 2, 3, 4, 5, 6, 7, 8)
        p = self.a.path_steps()
        self.assertEqual(p[0]['state'], 'done')
        self.assertEqual(p[1]['state'], 'now')
        self.tick(10)
        p = self.a.path_steps()
        self.assertEqual(p[1]['state'], 'done')  # a done pilot implies the usage checks
        self.assertEqual(p[2]['pct'], 50)
        self.tick(11, 12)
        self.assertEqual(self.a.path_steps()[3]['state'], 'done')

    def test_usage_flags_drive_real_usage(self):
        self.a.usage_tried = True
        self.a.save()
        self.assertEqual(self.a.path_steps()[1]['pct'], 33)

    def test_pages_and_edit_forms_render_and_save(self):
        r = self.client.get(reverse('pipeline:dashboard'))
        self.assertContains(r, 'scorechip')
        r = self.client.get(reverse('pipeline:account_detail', args=[self.a.pk]))
        self.assertContains(r, 'Deal snapshot')
        self.assertContains(r, 'Buying thesis in short')
        for section in ['people', 'move', 'usage', 'why', 'first', 'before', 'expand', 'commercial', 'whynot']:
            self.assertEqual(self.client.get(reverse('pipeline:edit_section', args=[self.a.pk, section])).status_code, 200, section)

    def test_next_actions_add_many_toggle_delete(self):
        from .models import Task
        pk = self.a.pk
        new = reverse('pipeline:item_new', args=[pk, 'action'])
        self.assertEqual(self.client.post(new, {'title': 'Send deck', 'owner': 'Sid', 'due_date': '2026-11-02'}).status_code, 200)
        self.assertEqual(self.client.post(new, {'title': 'Book Rob call'}).status_code, 200)  # owner and date optional
        self.assertEqual(self.client.post(new, {'title': ''}).status_code, 400)
        self.assertEqual(Task.objects.filter(account=self.a).count(), 2)
        t = Task.objects.get(title='Send deck')
        r = self.client.get(reverse('pipeline:account_detail', args=[pk]))
        self.assertContains(r, 'Send deck')
        self.assertContains(r, 'Book Rob call')
        self.client.post(reverse('pipeline:action_toggle', args=[pk, t.pk]))
        t.refresh_from_db()
        self.assertTrue(t.done)
        self.assertEqual(len(self.a.open_actions()), 1)
        self.client.post(reverse('pipeline:item_delete', args=[pk, 'action', t.pk]))
        self.assertEqual(Task.objects.filter(account=self.a).count(), 1)
        other = Account.objects.create(name='O', domain='o.io')
        ot = Task.objects.create(account=other, title='x')
        self.assertEqual(self.client.post(reverse('pipeline:action_toggle', args=[pk, ot.pk])).status_code, 404)

    def test_pending_actions_panel_lists_open_actions_across_accounts(self):
        from .models import Task
        other = Account.objects.create(name='Zed Bio', domain='zed.io')
        Task.objects.create(account=self.a, title='Send deck', owner='Sid')
        Task.objects.create(account=other, title='Call Zed', owner='Vedant', due_date=datetime.date(2026, 11, 3))
        Task.objects.create(account=other, title='Old thing', done=True)
        r = self.client.get(reverse('pipeline:dashboard'))
        for text in ('Pending actions', 'Send deck', 'Call Zed', 'Zed Bio', 'Vedant'):
            self.assertContains(r, text)
        self.assertNotContains(r, 'Old thing')

    def test_playbook_is_seeded_and_editable(self):
        from .models import UsageStage
        self.assertEqual(UsageStage.objects.count(), 5)
        r = self.client.get(reverse('pipeline:playbook'))
        self.assertContains(r, 'What healthy usage looks like')
        st = UsageStage.objects.first()
        r = self.client.post(reverse('pipeline:edit_usage_stage', args=[st.pk]),
                             {'name': 'Activated', 'window': 'First 3 days', 'healthy': 'x', 'credits': 'y', 'moves_on': 'z', 'gate': 'Gate: q'})
        self.assertEqual(r.status_code, 200)
        st.refresh_from_db()
        self.assertEqual(st.window, 'First 3 days')

    def test_login_required(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse('pipeline:playbook')).status_code, 302)


class InlineToggleTests(SnapshotTests):
    def test_stage_modal_renders_and_rules_page(self):
        self.assertEqual(self.client.get(reverse('pipeline:stage_edit', args=[self.a.pk, 8])).status_code, 200)
        self.assertEqual(self.client.get(reverse('pipeline:stage_edit', args=[self.a.pk, 99])).status_code, 404)
        r = self.client.get(reverse('pipeline:rules'))
        self.assertContains(r, 'Done when all of these are true')
        self.assertContains(r, 'Contract signed')

    def test_usage_flag_toggle_and_validation(self):
        url = reverse('pipeline:flag_toggle', args=[self.a.pk, 'usage_tried'])
        self.client.post(url)
        self.a.refresh_from_db()
        self.assertTrue(self.a.usage_tried)
        self.assertEqual(self.client.post(reverse('pipeline:flag_toggle', args=[self.a.pk, 'name'])).status_code, 404)
        self.assertEqual(self.client.get(url).status_code, 405)


class ForecastTests(TestCase):
    def test_parse_arr(self):
        from .forecast import parse_arr
        self.assertEqual(parse_arr('$30K'), 30000)
        self.assertEqual(parse_arr('$12-25K'), 18500)
        self.assertEqual(parse_arr('$1.2M'), 1200000)
        self.assertIsNone(parse_arr(''))

    def test_close_probability(self):
        from .forecast import close_probability
        self.assertAlmostEqual(close_probability(15, 0.2), 0.2)      # just had the first call
        self.assertAlmostEqual(close_probability(100, 0.2), 1.0)
        self.assertAlmostEqual(close_probability(0, 0.2), 0.0)
        self.assertLess(close_probability(5, 0.2), 0.2)              # before the first call
        self.assertGreater(close_probability(50, 0.2), 0.2)

    def _acct(self, name, score, val, days, team=None, advisors='', text='', done=False):
        import datetime
        from types import SimpleNamespace as NS
        today = datetime.date(2026, 10, 27)
        return NS(name=name, score=score, deal_value=val, sales_marketing_team=team, advisors=advisors, signal_text=text,
                  contract_info={'done': done, 'date': today + datetime.timedelta(days=days)})

    def test_predict_tier(self):
        from .forecast import predict_tier
        tier = lambda **kw: predict_tier(self._acct('A', 10, kw.pop('val', ''), 100, **kw), kw.get('done', False))
        self.assertEqual(tier(team=5)[0]['name'], 'Starter')
        self.assertEqual(tier(team=40)[0]['name'], 'Growth')
        self.assertEqual(tier(team=400)[1], 72000)
        self.assertEqual(tier(team=5, text='wants Salesforce sync')[0]['name'], 'Growth')
        self.assertEqual(tier(team=5, text='needs a dedicated instance')[0]['name'], 'Enterprise')
        self.assertEqual(tier(team=5, val='$20K')[1], 36000)         # nothing below Starter
        self.assertEqual(tier(team=5, val='$60K')[1], 60000)         # a real estimate of $36K or more wins
        arr = predict_tier(self._acct('S', 100, '$45K', 0, team=3), True)
        self.assertEqual((arr[0]['name'], arr[1]), ('Growth', 45000))

    def test_build_timing_and_tiers(self):
        import datetime
        from .forecast import build, advisor_names
        today = datetime.date(2026, 10, 27)
        self.assertEqual(advisor_names('Mak and PK, not Madhu'), ['Mak', 'PK'])
        warm = self._acct('Warm', 15, '', 135, team=300, advisors='Mak')
        cold = self._acct('Cold', 15, '', 135, team=5)
        out = build([warm, cold], today, cycle_months=3, conversion=0.5)
        by = {e['name']: e for e in out['entries']}
        # large team with an advisor keeps the 91 day cycle plus the Enterprise security review; small team, no advisor is slower
        self.assertEqual((by['Warm']['date'] - today).days, 91 + 45)
        self.assertGreater(by['Cold']['date'], by['Warm']['date'])
        self.assertEqual((by['Warm']['tier'], by['Cold']['tier']), ('Enterprise', 'Starter'))
        pts = out['points']
        self.assertEqual(len(pts), 19)
        self.assertEqual(pts[0]['accounts'], 0)
        self.assertEqual(pts[18]['accounts'], 1)                      # 2 x 0.5 = 1 account, the likelier is chosen
        self.assertEqual(pts[18]['by_tier']['enterprise'] + pts[18]['by_tier']['starter'], pts[18]['arr'])
        arr = [p['arr'] for p in pts]
        self.assertEqual(arr, sorted(arr))
        done = build([self._acct('Live', 100, '$45K', 0, done=True)], today)
        self.assertEqual(done['signed'], ['Live'])
        self.assertEqual(done['points'][0]['arr'], 45000)

    def test_cold_accounts_queue_least_ready_last(self):
        import datetime
        from .forecast import build
        today = datetime.date(2026, 10, 27)
        accts = [self._acct('C%02d' % i, 0, '', 135, team=5) for i in range(13)]
        accts.append(self._acct('Advised', 0, '', 135, team=5, advisors='PK'))
        by = {e['name']: e['date'] for e in build(accts, today)['entries']}
        self.assertEqual(by['Advised'], min(by.values()))                 # the advised account starts first
        self.assertGreater(max(by.values()), min(by.values()) + datetime.timedelta(days=30))   # the rest are spread out

    def test_dashboard_shows_forecast(self):
        from django.contrib.auth import get_user_model
        user = get_user_model().objects.create_user(email='f@x.io', password='pw-123456')
        self.client.force_login(user)
        Account.objects.create(name='A', domain='a.com')
        self.assertContains(self.client.get('/'), 'id="arr-data"')


class UsageVisualTests(Base):
    """Product usage shapes and the recordings tab, with PostHog answered from fixtures."""

    def test_replay_helpers(self):
        from . import posthog
        self.assertEqual(posthog.area_of('https://app.lunartree.bio/biolens/workspaces/5af5f95f-3b60-4e6b-b9ef-a050b72202b2/companies'), 'Workspace companies')
        self.assertEqual(posthog.area_of('https://app.lunartree.bio/login?next=/x'), 'Signing in')
        self.assertEqual(posthog.area_of('https://app.lunartree.bio/biolens'), 'Home')
        self.assertIsNone(posthog.area_of('https://app.lunartree.bio/somewhere/else'))
        self.assertEqual([posthog.bucket(s) for s in (5, 30, 119, 120, 599, 600, 1799, 1800, 99999)],
                         ['blip', 'short', 'short', 'mid', 'mid', 'long', 'long', 'deep', 'deep'])
        self.assertEqual(posthog._title([('Sent an email', 'act'), ('Viewed a company', 'view')], ['Home']), 'Sent an email · Viewed a company')
        self.assertEqual(posthog._title([], ['Signing in']), 'Sign-in only')
        self.assertEqual(posthog._title([], ['Signing in', 'Home']), 'Browsed Home')

    def test_posthog_outage_retries_then_falls_back_to_last_saved_copy(self):
        import io
        import urllib.error
        from unittest import mock
        from django.core.cache import cache
        from . import posthog
        from .models import PostHogSnapshot

        def err(code, body):
            return urllib.error.HTTPError('u', code, 'x', {}, io.BytesIO(body))
        self.assertTrue(posthog._transient(err(500, b'{"code":"network_error"}')))
        self.assertTrue(posthog._transient(err(503, b'')))
        self.assertFalse(posthog._transient(err(500, b'{"code":"query_error"}')))
        self.assertFalse(posthog._transient(err(400, b'')))

        cache.clear()
        good = [['a@x.com', 'Ann', 3, 1, 1, 0, 0, 2, 1, '2026-12-01T10:00:00Z', 0]]
        with mock.patch.object(posthog, 'hql_all', return_value=[(1, good)]), \
                mock.patch.dict('os.environ', {'POSTHOG_PROJECT_IDS': '1'}):
            self.assertEqual(posthog.usage(30)['users'][0]['email'], 'a@x.com')
        self.assertTrue(PostHogSnapshot.objects.filter(key='posthog-usage-30').exists())

        cache.clear()
        with mock.patch.object(posthog, 'hql_all', side_effect=err(500, b'{"code":"network_error"}')):
            data = posthog.usage(30)
            self.assertEqual(data['users'][0]['email'], 'a@x.com')
            self.assertIsNotNone(data['stale'])
            r = self.client.get('/usage/?tab=accounts')
        self.assertContains(r, 'PostHog is not answering right now')
        self.assertNotContains(r, 'Could not load usage')

        cache.clear()
        PostHogSnapshot.objects.all().delete()
        with mock.patch.object(posthog, 'hql_all', side_effect=err(500, b'{"code":"network_error"}')):
            self.assertContains(self.client.get('/usage/?tab=accounts'), 'Could not load usage')

    def test_duration_filters(self):
        from .templatetags.pipeline_extras import clock, spent
        self.assertEqual(clock(65), '1:05')
        self.assertEqual(clock(3729), '1:02:09')
        self.assertEqual(clock(170310), '47h 18m')
        self.assertEqual(spent(45), '45s')
        self.assertEqual(spent(720), '12 min')
        self.assertEqual(spent(11100), '3h 05m')

    def test_shape_counts_page_views_and_builds_strips(self):
        import datetime
        from . import posthog
        today = datetime.datetime.now(datetime.timezone.utc).date()
        day = today.isoformat()
        user = {'email': 'a@x.com', 'name': 'Ann Lee', 'evts': 3, 'sessions': 2, 'acts': 1, 'ai': 1, 'rage': 0, 'pvs': 12,
                'feats': 2, 'last_seen': day, 'profiles': 4, 'tier': posthog.tier({'acts': 1, 'feats': 2, 'evts': 3, 'pvs': 12})}
        self.assertEqual(user['tier'], 'Active')
        self.assertEqual(posthog.tier({'acts': 0, 'feats': 1, 'evts': 3, 'pvs': 12}), 'Browser')
        rows = [{'account': self.account, 'users': [user], 'evts': 3, 'sessions': 2, 'acts': 1, 'ai': 1, 'rage': 0, 'profiles': 4,
                 'last_seen': day, 'feats': 2}]
        counts = [1] + [0] * (len(posthog.ACTIONS) - 1)
        daily = [{'day': day, 'email': 'a@x.com', 'account': self.account, 'pvs': 12, 'counts': counts, 'total': 3}]
        sh = posthog.shape(rows, daily, 7)
        self.assertEqual(len(sh['series']), 8)
        self.assertEqual(sh['series'][-1]['total'], 15)  # 12 page views + 3 tracked events
        self.assertEqual(sh['series'][-1]['share'], 7)  # 1 of 15 is an action
        card = sh['cards'][0]
        self.assertEqual(card['active_days'], 1)
        self.assertGreaterEqual(card['strip'][-1]['lvl'], 1)
        self.assertEqual(card['people'][0]['ini'], 'AL')
        self.assertEqual(sh['features'][0]['label'], 'Company profiles read')
        active = next(t for t in sh['mix'] if t['tier'] == 'Active')
        self.assertEqual(active['people'], [{'who': 'Ann Lee', 'account': self.account.name}])

    def test_usage_tabs_render(self):
        import datetime
        from unittest import mock
        from . import posthog
        now = datetime.datetime.now(datetime.timezone.utc)
        day = now.date().isoformat()
        user = {'email': 'a@x.com', 'name': 'Ann Lee', 'evts': 3, 'sessions': 2, 'acts': 1, 'ai': 0, 'rage': 0, 'pvs': 5,
                'feats': 2, 'last_seen': day, 'profiles': 0, 'tier': 'Active'}
        rows = [{'account': self.account, 'users': [user], 'evts': 3, 'sessions': 2, 'acts': 1, 'ai': 0, 'rage': 0, 'profiles': 0,
                 'last_seen': day, 'feats': 2}]
        daily = [{'day': day, 'email': 'a@x.com', 'account': self.account, 'pvs': 5, 'counts': [0] * len(posthog.ACTIONS), 'total': 3}]
        totals = {'users': 1, 'matched_users': 1, 'evts': 3, 'acts': 1, 'ai': 0, 'rage': 0}
        rec = {'id': 'sess-1', 'url': 'https://us.posthog.com/project/1/replay/sess-1', 'email': 'a@x.com', 'name': 'Ann Lee', 'ini': 'AL',
               'country': 'India', 'browser': 'Chrome', 'os': 'Mac OS X', 'device': 'Desktop', 'start': now - datetime.timedelta(hours=2),
               'dur': 400, 'active': 60, 'clicks': 5, 'keys': 2, 'errors': 0, 'areas': ['Home'], 'pages': 3,
               'marks': [{'at': 10.5, 'kind': 'act'}, {'at': 50, 'kind': 'rage'}], 'did': ['Sent an email'], 'rage': 1,
               'title': 'Sent an email', 'bucket': 'mid', 'live': 15}
        self.account.domain = 'x.com'
        self.account.save()
        with mock.patch.object(posthog, 'join', return_value=(rows, [], daily, totals)), \
                mock.patch.object(posthog, 'recordings', return_value=[dict(rec)]):
            for tab in ('overview', 'accounts', 'users', 'daily', 'unmatched'):
                r = self.client.get(reverse('pipeline:usage') + '?tab=' + tab)
                self.assertEqual(r.status_code, 200, tab)
                self.assertNotContains(r, 'Could not load usage', msg_prefix=tab)
            r = self.client.get(reverse('pipeline:usage') + '?tab=recordings')
            self.assertContains(r, 'rec__thumb--mid')
            self.assertContains(r, 'https://us.posthog.com/project/1/replay/sess-1')
            self.assertContains(r, 'Sent an email')
            self.assertContains(r, '6:40')
            self.assertContains(r, 'mk--rage')
            self.assertContains(r, 'data-acct="%d"' % self.account.pk)
            daily[0]['counts'] = [2] + [0] * (len(posthog.ACTIONS) - 1)
            daily[0]['extra'] = [3, 0, 0, 0, 0]
            r = self.client.get(reverse('pipeline:usage') + '?tab=daily')
            self.assertContains(r, 'bd__seg bd__c0')
            self.assertContains(r, 'bd__seg bd__c8')
            self.assertNotContains(r, 'bd__seg bd__c13')
            r = self.client.get(reverse('pipeline:usage') + '?tab=daily&views=1')
            self.assertContains(r, 'bd__seg bd__c13')
            r = self.client.get(reverse('pipeline:usage') + '?tab=daily')
            self.assertContains(r, 'Ann Lee')
            r = self.client.get(reverse('pipeline:usage') + '?tab=daily&account=999999')
            self.assertEqual(r.status_code, 200)
            r = self.client.get(reverse('pipeline:usage') + '?tab=users&account=%d' % self.account.pk)
            self.assertContains(r, 'See log')
            self.assertContains(r, 'aria-pressed="true"')
            r = self.client.get(reverse('pipeline:usage') + '?tab=users&account=999999')
            self.assertContains(r, 'a@x.com')  # an unknown company leaves the list unfiltered
            page = {'ts': now, 'path': '/biolens/companies/4427', 'area': 'Company profile', 'sid': 'sess-1', 'pid': 1}
            with mock.patch.object(posthog, 'user_log', return_value=[dict(page)]):
                r = self.client.get(reverse('pipeline:usage_user') + '?email=a@x.com')
            self.assertContains(r, '/biolens/companies/4427')
            self.assertNotContains(r, 'Watch session')
            self.assertContains(r, 'rec__thumb--mid')
            self.assertContains(r, 'Sent an email')


class MappedUniverseTests(Base):
    def setUp(self):
        super().setUp()
        from .models import MappedCompany
        rows = [(1, 'Alpha CRO', 'alpha.com', 'CRO', 'United States', 'Boston', 'MA'),
                (2, 'Beta Reagents', 'beta.com', 'Reagents', 'United States', 'Austin', 'TX'),
                (3, 'Gamma CDMO', 'gamma.de', 'CDMO', 'Germany', 'Berlin', ''),
                (4, 'Delta Packaging', '', 'Packaging', '', '', '')]
        from .models import world_region
        for i, name, dom, seg, country, city, state in rows:
            MappedCompany.objects.create(map_id=i, name=name, domain=dom, segment=seg, country=country, city=city, state=state,
                                         world_region=world_region(country), latitude=52.5 if i == 3 else None, longitude=13.4 if i == 3 else None,
                                         logo_url='https://example.com/l.png' if i == 1 else '')
        for i in range(5, 70):
            MappedCompany.objects.create(map_id=i, name='Filler %02d' % i, segment='CRO', country='United States')
        self.url = reverse('pipeline:mapped_universe')

    def names(self, r):
        return [c.name for c in r.context['page']]

    def test_list_is_paginated_and_shows_logo_or_initial(self):
        r = self.client.get(self.url)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.context['page']), 50)
        self.assertEqual(r.context['shown'], 70)
        self.assertContains(r, 'https://example.com/l.png')
        self.assertContains(r, 'logo__ini')
        self.assertEqual(len(self.client.get(self.url + '?page=2').context['page']), 20)

    def test_quick_filters(self):
        self.assertEqual(self.names(self.client.get(self.url + '?segment=CDMO')), ['Gamma CDMO'])
        self.assertEqual(sorted(self.names(self.client.get(self.url + '?segment=CDMO&segment=Reagents'))), ['Beta Reagents', 'Gamma CDMO'])
        self.assertEqual(self.names(self.client.get(self.url + '?region=Europe')), ['Gamma CDMO'])
        self.assertEqual(sorted(self.names(self.client.get(self.url + '?region=Unknown'))), ['Delta Packaging', 'OneSource'])
        self.assertEqual(self.names(self.client.get(self.url + '?country=Germany')), ['Gamma CDMO'])
        self.assertEqual(self.names(self.client.get(self.url + '?state=TX')), self.names(self.client.get(self.url)))  # ignored without a country
        us = self.url + '?country=United States'
        self.assertEqual(self.names(self.client.get(us + '&state=TX')), ['Beta Reagents'])
        self.assertEqual(sorted(self.names(self.client.get(us + '&state=TX&state=MA'))), ['Alpha CRO', 'Beta Reagents'])
        self.assertNotContains(self.client.get(self.url), 'US states')
        self.assertContains(self.client.get(us), 'US states')
        self.assertEqual(self.names(self.client.get(self.url + '?q=berlin')), ['Gamma CDMO'])
        self.assertEqual(self.names(self.client.get(self.url + '?q=alpha.com')), ['Alpha CRO'])
        self.assertNotIn('Alpha CRO', self.names(self.client.get(self.url + '?logo=no')))

    def test_map_view_has_points_and_shares_filters(self):
        r = self.client.get(self.url + '?view=map&region=Europe')
        self.assertEqual(r.status_code, 200)
        self.assertEqual([p['n'] for p in r.context['points']], ['Gamma CDMO'])
        self.assertContains(r, 'mu-map')
        r = self.client.get(self.url + '?view=map')
        self.assertEqual(r.context['mapped'], 1)
        self.assertEqual(r.context['not_mapped'], 69)
        self.assertEqual(len(self.client.get(self.url + '?located=no').context['page']), 50)

    def test_suggest_dropdown(self):
        u = reverse('pipeline:mapped_suggest')
        self.assertEqual(self.client.get(u + '?q=a').json()['results'], [])
        names = [r['name'] for r in self.client.get(u + '?q=ga').json()['results']]
        self.assertEqual(names, ['Gamma CDMO'])
        self.assertEqual(len(self.client.get(u + '?q=filler').json()['results']), 8)
        self.assertEqual(self.client.get(u + '?q=filler&region=Europe').json()['results'], [])

    def test_requires_login(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 302)

    def test_import_rules(self):
        from .management.commands.import_mapped_universe import keep, name_key, root, host
        base = {'segment': 'Equipment', 'industry': ''}
        self.assertTrue(keep(dict(base, industry='research')))
        self.assertFalse(keep(dict(base, industry='medical devices')))
        self.assertFalse(keep({'segment': 'Pharma / Biotech', 'industry': ''}))
        self.assertFalse(keep({'segment': 'CRO', 'industry': 'information technology & services'}))
        self.assertTrue(keep({'segment': 'CDMO/CRO', 'industry': 'pharmaceuticals'}))
        self.assertEqual(root(host('https://www.Shilpabio.com/x')), 'shilpabio.com')
        self.assertEqual(root('bio.co.uk'), 'bio.co.uk')
        self.assertEqual(name_key('Acme Pharma, Inc.'), name_key('ACME'))


class MappedPipelineTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('m@lunartree.bio', 'pw-123456')
        self.client.force_login(self.user)

    def test_new_account_joins_universe_once(self):
        from .models import MappedCompany
        a = Account.objects.create(name='Acme Bio', domain='acmebio.com', segment='cdmo')
        self.assertEqual(MappedCompany.objects.filter(domain='acmebio.com').count(), 1)
        from .models import ensure_mapped
        ensure_mapped(a)
        self.assertEqual(MappedCompany.objects.filter(domain='acmebio.com').count(), 1)

    def test_list_marks_pipeline_and_filters(self):
        from .models import MappedCompany
        a = Account.objects.create(name='Acme Bio', domain='acmebio.com', segment='cdmo')
        MappedCompany.objects.create(map_id=1, name='Other Co', domain='other.com', segment='CRO')
        r = self.client.get('/mapped-universe/')
        self.assertContains(r, 'Already in Pipeline')
        self.assertContains(r, 'data-fill-domain="other.com"')
        r = self.client.get('/mapped-universe/?pipe=out')
        self.assertNotContains(r, 'Already in Pipeline')
        r = self.client.get('/mapped-universe/?pipe=in')
        self.assertContains(r, 'Acme Bio')
        self.assertNotContains(r, 'Other Co')


class FunnelTests(TestCase):
    def test_build_orders_paths_and_counts_furthest_step(self):
        from datetime import datetime
        from unittest import mock
        from . import funnel
        t = lambda m: datetime(2026, 1, 1, 0, m)
        fake = {(234813, 'a@x.com'): {'visit': t(0), 'look': t(1), 'dig': t(2)},
                (234813, 'b@x.com'): {'visit': t(0), 'look': t(3), 'work': t(4), 'reach': t(5)},
                (600726, 'c@y.com'): {'visit': t(0)}}
        with mock.patch.object(funnel, 'users', return_value=fake):
            f = funnel.build([], 30)
            self.assertEqual([r['n'] for r in f['rows']], [3, 2, 2, 1, 1, 1])
            self.assertEqual(f['rows'][0]['stopped'], 1)
            self.assertTrue(f['sankey']['links'])
            self.assertEqual(f['total'], 3)

    def test_sankey_by_sessions_counts_visits_not_people(self):
        from datetime import datetime
        from unittest import mock
        from . import funnel
        t = lambda m: datetime(2026, 1, 1, 0, m)
        people = {(234813, 'a@x.com'): {'visit': t(0), 'home': t(0), 'look': t(1)}}
        visits = {(234813, 'a@x.com', 's1'): {'visit': t(0), 'home': t(0)},
                  (234813, 'a@x.com', 's2'): {'visit': t(5), 'look': t(6)}}
        with mock.patch.object(funnel, 'users', return_value=people), mock.patch.object(funnel, 'sessions', return_value=visits):
            by_user = funnel.build([], 30)
            by_visit = funnel.build([], 30, by='sessions')
        self.assertEqual(by_user['sankey']['nodes'][0]['n'], 1)
        self.assertEqual(by_visit['sankey']['nodes'][0]['n'], 2)
        self.assertEqual(by_visit['total'], 1)  # the bars stay per person
        self.assertIn('Opened Homepage', {n['label'] for n in by_visit['sankey']['nodes']})

    def test_build_filters_to_one_account(self):
        from datetime import datetime
        from unittest import mock
        from . import funnel
        a = Account.objects.create(name='Acme', domain='x.com')
        Account.objects.create(name='Other', domain='y.com')
        t = lambda m: datetime(2026, 1, 1, 0, m)
        fake = {(234813, 'a@x.com'): {'visit': t(0), 'look': t(1)}, (600726, 'c@y.com'): {'visit': t(0)}}
        accounts = list(Account.objects.all())
        with mock.patch.object(funnel, 'users', return_value=fake):
            self.assertEqual({c['name'] for c in funnel.build(accounts, 30)['chips']}, {'Acme', 'Other'})
            f = funnel.build(accounts, 30, a.pk)
            self.assertEqual((f['total'], f['picked'].pk), (1, a.pk))
            self.assertEqual(funnel.build(accounts, 30, 99999)['total'], 2)


class DigestHealthTests(Base):
    def setUp(self):
        super().setUp()
        from django.core.cache import cache
        cache.clear()

    def data(self):
        rows = [('Ann@onesource.com', '2026-11-23', 'digest_email_sent', None, 1), ('ann@onesource.com', '2026-11-24', 'digest_email_sent', None, 1),
                ('bob@onesource.com', '2026-11-23', 'digest_email_sent', None, 1), ('bob@onesource.com', '2026-11-24', 'digest_email_skipped', 'user_opted_out', 1),
                ('x@nowhere.org', '2026-11-24', 'digest_email_sent', None, 1)]
        return {'rows': rows, 'opened': {'ann@onesource.com': '2026-11-20T00:00:00Z'}}

    def test_build_marks_sent_and_skipped_and_never_opened(self):
        from unittest import mock
        from . import digests
        with mock.patch.object(digests, 'data', return_value=self.data()):
            d = digests.build([self.account], 30)
        c = d['cards'][0]
        self.assertEqual((c['sent'], c['skipped'], c['receiving'], c['never']), (3, 1, 2, 1))
        self.assertEqual([s['state'] for s in c['strip']], ['ok', 'ok'])
        people = {p['email']: p for p in c['people']}
        self.assertEqual((people['ann@onesource.com']['state'], people['bob@onesource.com']['state']), ('ok', 'bad'))
        self.assertEqual(people['bob@onesource.com']['why'], 'opted out')
        self.assertEqual(people['bob@onesource.com']['opened'], '')
        self.assertEqual(d['run_days'], 2)

    def test_tab_renders(self):
        from unittest import mock
        from . import digests
        with mock.patch.object(digests, 'data', return_value=self.data()):
            r = self.client.get(reverse('pipeline:usage') + '?tab=digests')
        self.assertContains(r, 'never opened')
        self.assertContains(r, 'dg__dot--bad')

    def test_digest_events_never_count_as_activity(self):
        from . import posthog
        self.assertIn("event NOT LIKE 'digest_email%'", posthog._where(30))


class MappedPeopleTests(Base):
    def setUp(self):
        super().setUp()
        from .models import MappedCompany, MappedPerson
        self.co = MappedCompany.objects.create(map_id=5, name='Zeta Labs', domain='zeta.com', segment='CRO', city='Boston', country='United States', state='MA')
        self.ann = MappedPerson.objects.create(company=self.co, domain='zeta.com', source_id=1, name='Ann Lee', title='VP Sales', email='ann@zeta.com',
                                               phone='+1 (555) 010-2000', linkedin_url='https://linkedin.com/in/ann', role='champion')
        self.bob = MappedPerson.objects.create(company=self.co, domain='zeta.com', source_id=2, name='Bob Ray', email='bob@zeta.com')

    def test_company_page_lists_people_with_buttons(self):
        r = self.client.get(reverse('pipeline:mapped_company', args=[self.co.pk]))
        self.assertContains(r, 'Zeta Labs')
        self.assertContains(r, 'Ann Lee')
        self.assertContains(r, 'href="https://linkedin.com/in/ann"')
        self.assertContains(r, 'href="mailto:ann@zeta.com"')
        self.assertContains(r, 'href="tel:+15550102000"')  # a call button only where there is a number
        self.assertNotContains(r, 'tel:' + 'None')
        self.assertContains(r, 'Add to pipeline')

    def test_warm_connections_are_tagged_and_filterable(self):
        from .models import MappedCompany
        self.ann.warm_via = 'Vedant, PK'
        self.ann.save()
        cold = MappedCompany.objects.create(map_id=6, name='Cold Co', domain='cold.com', segment='CRO')
        r = self.client.get(reverse('pipeline:mapped_company', args=[self.co.pk]))
        self.assertContains(r, 'Warm connection', count=2)  # the company tag and Ann's tag
        self.assertContains(r, 'via Vedant')
        self.assertContains(r, 'via PK')
        self.assertContains(self.client.get(reverse('pipeline:mapped_universe')), 'mu__nm mu__nm--warm', count=1)
        r = self.client.get(reverse('pipeline:mapped_universe') + '?warm=1')
        self.assertContains(r, 'Zeta Labs')
        self.assertNotContains(r, 'Cold Co')

    def test_company_in_pipeline_goes_to_its_thesis(self):
        a = Account.objects.create(name='Zeta', domain='zeta.com')
        r = self.client.get(reverse('pipeline:mapped_company', args=[self.co.pk]))
        self.assertRedirects(r, reverse('pipeline:account_detail', args=[a.pk]) + '#people', fetch_redirect_response=False)

    def test_org_grid_has_twelve_cells_and_places_untagged_people_by_title(self):
        from .views import org_grid
        rows = [dict(name=n, title=t, key=n.lower(), ai_role='', ai_label='', ai_reason='', lane='', boss='', reports_to='', manual=False, linkedin='', email='', role='')
                for n, t in [('A', 'Chief Executive Officer'), ('B', 'Vice President, Sales'), ('C', 'Director of Quality'), ('D', 'Marketing Manager')]]
        grid = org_grid(rows)
        self.assertEqual([c['name'] for c in grid], ['C-suite', 'BD & Commercial', 'Science & Technical', 'Others'])
        self.assertEqual(sum(len(c['cells']) for c in grid), 12)
        where = {p['name']: (c['key'], cell['key']) for c in grid for cell in c['cells'] for p in cell['people']}
        self.assertEqual(where['A'][0], 'c_suite')
        self.assertEqual(where['B'], ('bd', 'mid'))
        self.assertEqual(where['C'], ('sci', 'mid'))
        self.assertEqual(where['D'], ('bd', 'end'))
        tagged = [dict(r, ai_role='decision_maker', ai_label='Decision maker', lane='sci') if r['name'] == 'C' else r for r in rows]
        self.assertEqual({p['name']: (c['key'], cell['key']) for c in org_grid(tagged) for cell in c['cells'] for p in cell['people']}['C'], ('sci', 'lead'))

    def test_people_table_lists_named_and_mapped_people_once(self):
        a = Account.objects.create(name='Zeta', domain='zeta.com', champion='Ann Lee, VP Sales', buyer='Cal Moss (CEO): likely signer')
        r = self.client.get(reverse('pipeline:account_detail', args=[a.pk]))
        self.assertContains(r, '<h2 class="t-h3">People</h2>', html=False)
        self.assertNotContains(r, 'Other people in company')
        self.assertContains(r, 'Bob Ray')
        self.assertContains(r, 'Cal Moss')
        self.assertContains(r, 'ann@zeta.com')  # Ann is named as champion and also mapped: one row, with her email
        self.assertEqual(r.content.decode().count('ann@zeta.com'), 4)  # mailto and its text in the table and again in the org chart, not two rows
        from .views import people_table
        rows = people_table(a)
        self.assertEqual([(x['name'], x['role']) for x in rows if x['named']], [('Cal Moss', 'Buyer'), ('Ann Lee', 'Champion')])

    def test_people_follow_a_company_that_joins_the_pipeline_even_if_its_row_goes(self):
        from .models import MappedCompany
        a = Account.objects.create(name='Zeta', domain='zeta.com')
        MappedCompany.objects.filter(pk=self.co.pk).delete()  # the old row can be replaced when a company joins
        self.assertContains(self.client.get(reverse('pipeline:account_detail', args=[a.pk])), 'Bob Ray')

    def test_import_command_adds_reliable_people_once(self):
        from io import StringIO
        from unittest import mock
        from django.core.management import call_command
        from .management.commands import import_mapped_people as cmd
        from .models import MappedPerson
        rows = [dict(id=10, name='Cy Dee', title='CEO', email='Cy@Zeta.com', phone='', linkedin='linkedin.com/in/cy', role='', company_id=5, site='zeta.com'),
                dict(id=11, name='Cy Dee', title='CEO', email='cy@zeta.com', phone='', linkedin='', role='', company_id=5, site='zeta.com'),  # same person twice
                dict(id=12, name='Lost Co', title='', email='x@nowhere.org', phone='', linkedin='', role='', company_id=99, site='nowhere.org')]
        with mock.patch.object(cmd, 'fetch', return_value=rows):
            call_command('import_mapped_people', stdout=StringIO())
            call_command('import_mapped_people', stdout=StringIO())  # re-running adds nothing
        cy = MappedPerson.objects.get(source_id=10)
        self.assertEqual((cy.email, cy.linkedin_url, cy.company_id), ('cy@zeta.com', 'https://linkedin.com/in/cy', self.co.pk))
        self.assertFalse(MappedPerson.objects.filter(source_id__in=[11, 12]).exists())
        self.assertEqual(MappedPerson.objects.count(), 3)


class AppModeTests(Base):
    """One codebase, two deployments: APP_MODE decides what each one serves."""

    def serve(self, mode):
        import importlib
        import sys
        from django.test import override_settings
        from django.urls import clear_url_caches
        ctx = override_settings(APP_MODE=mode, LOGIN_REDIRECT_URL='pipeline:usage' if mode == 'usage' else 'pipeline:dashboard')
        ctx.enable()
        self.addCleanup(self.restore, ctx)
        clear_url_caches()
        importlib.reload(sys.modules['pipeline.urls'])
        importlib.reload(sys.modules['config.urls'])

    def restore(self, ctx):
        import importlib
        import sys
        from django.urls import clear_url_caches
        ctx.disable()
        clear_url_caches()
        importlib.reload(sys.modules['pipeline.urls'])
        importlib.reload(sys.modules['config.urls'])

    def usage_page(self, tab='overview'):
        from unittest import mock
        from . import posthog
        totals = {'users': 0, 'matched_users': 0, 'evts': 0, 'acts': 0, 'ai': 0, 'rage': 0}
        with mock.patch.object(posthog, 'join', return_value=([], [], [], totals)):
            return self.client.get('/usage/?tab=' + tab)

    def test_usage_deployment_serves_only_usage(self):
        self.serve('usage')
        self.assertRedirects(self.client.get('/'), '/usage/', fetch_redirect_response=False)
        r = self.usage_page()
        self.assertContains(r, 'shell--solo')
        self.assertContains(r, 'Digest health')  # the views are in the sidebar
        self.assertContains(r, 'sidewin')  # and so is the window
        self.assertNotContains(r, 'Pending actions')
        self.assertNotContains(r, 'Scoring rules')
        for url in ('/actions/', '/rules/', '/health-check/', '/playbook/', '/mapped-universe/', '/accounts/%d/' % self.account.pk):
            self.assertEqual(self.client.get(url).status_code, 404, url)

    def test_usage_deployment_links_accounts_to_the_pipeline_deployment(self):
        from django.test import override_settings
        self.serve('usage')
        from django.template import Context, Template
        out = lambda: Template('{% load pipeline_extras %}{% account_url 7 %}').render(Context())
        self.assertEqual(out(), '#')
        with override_settings(PIPELINE_URL='https://pipe.example.com'):
            self.assertEqual(out(), 'https://pipe.example.com/accounts/7/')

    def test_pipeline_deployment_has_no_usage(self):
        self.serve('pipeline')
        r = self.client.get('/')
        self.assertNotContains(r, 'Product usage')
        self.assertContains(r, 'Scoring rules')
        self.assertEqual(self.client.get('/usage/').status_code, 404)
        self.assertEqual(self.client.get('/usage/live.json').status_code, 404)

    def test_default_deployment_serves_everything(self):
        self.serve('all')
        self.assertContains(self.client.get('/'), 'Product usage')
        self.assertEqual(self.usage_page().status_code, 200)
        self.assertNotContains(self.usage_page(), 'shell--solo')

    def test_login_pictures_differ(self):
        self.client.logout()
        self.serve('usage')
        self.assertContains(self.client.get('/accounts/login/'), 'data-usageviz')
        self.serve('pipeline')
        r = self.client.get('/accounts/login/')
        self.assertContains(r, 'data-globe')
        self.assertNotContains(r, 'data-usageviz')


class LiveUsersTests(Base):
    def setUp(self):
        super().setUp()
        from django.core.cache import cache
        cache.delete('posthog-live')

    def test_live_counts_people_across_projects_and_matches_account(self):
        from unittest import mock
        from . import posthog
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        rows = [('Ann Lee@Acme.com', 'Ann', now, 'https://app.x/biolens/companies/1', 's1')]
        Account.objects.create(name='Acme', domain='acme.com')
        with mock.patch.object(posthog, 'hql', return_value=rows):
            r = self.client.get(reverse('pipeline:usage_live'))
        data = r.json()
        self.assertEqual(data['count'], 1)  # the same person in both projects is counted once
        self.assertEqual(data['people'][0]['account'], 'Acme')
        self.assertEqual(data['people'][0]['area'], 'Company profile')

    def test_live_is_quiet_when_posthog_fails(self):
        from unittest import mock
        from . import posthog
        with mock.patch.object(posthog, 'hql', side_effect=OSError('down')):
            self.assertEqual(self.client.get(reverse('pipeline:usage_live')).json()['count'], 0)


class UsageInsightTests(Base):
    def stream(self, tab='funnel', content=None, days=30, **kw):
        import json
        from unittest import mock
        from . import insights
        content = content or {'headline': 'h', 'highlights': ['a'], 'insights': ['b'], 'outliers': [], 'risks': ['c']}
        evs = [{'t': 'delta', 'v': 'HEADLINE: h'}, {'t': 'done', 'content': content, 'provider': 'OpenAI'}]
        with mock.patch.object(insights, 'generate_stream', return_value=iter(evs)):
            r = self.client.post(reverse('pipeline:usage_insights'), dict({'tab': tab, 'days': days}, **kw))
            body = b''.join(r.streaming_content).decode() if r.streaming else ''  # the stream is lazy, so read it while patched
        return r, [json.loads(l) for l in body.splitlines()]

    def test_panel_is_folded_and_offers_expand_only_once_generated(self):
        from unittest import mock
        from . import posthog
        url = reverse('pipeline:usage') + '?tab=funnel'
        with mock.patch.object(posthog, 'hql', return_value=[]):
            fresh = self.client.get(url).content.decode()
            self.stream()
            done = self.client.get(url).content.decode()
        self.assertIn('Generate insights', fresh)
        self.assertRegex(fresh, r'data-insights-toggle[^>]*hidden')  # nothing to expand yet
        self.assertIn('New insights', done)
        self.assertNotRegex(done, r'data-insights-toggle[^>]*hidden')
        self.assertRegex(done, r'data-insights-body hidden')  # folded until someone clicks Expand

    def test_generate_streams_and_is_shared_and_replaced(self):
        from .models import UsageInsight
        r, evs = self.stream()
        self.assertEqual([e['t'] for e in evs], ['delta', 'done'])
        self.assertEqual(UsageInsight.objects.get(tab='funnel', days=30).generated_by, 'a@b.co')
        self.stream(content={'headline': 'second', 'highlights': ['a'], 'insights': [], 'outliers': [], 'risks': []})
        self.assertEqual(UsageInsight.objects.filter(tab='funnel', days=30).count(), 1)
        self.assertEqual(UsageInsight.objects.get(tab='funnel', days=30).content['headline'], 'second')
        self.assertContains(self.client.get(reverse('pipeline:usage') + '?tab=funnel'), 'second')

    def test_bad_tab_and_method(self):
        r, _ = self.stream(tab='nope')
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.client.get(reverse('pipeline:usage_insights')).status_code, 405)
        self.client.logout()
        self.assertEqual(self.client.post(reverse('pipeline:usage_insights'), {'tab': 'funnel'}).status_code, 302)

    def test_parse_and_fallback_to_groq(self):
        import os
        from unittest import mock
        from . import insights
        self.assertEqual(insights.parse('HEADLINE: x\nHIGHLIGHTS:\n- one\n  more\nRISKS:\n- r')['highlights'], ['one more'])
        good = 'HEADLINE: ok\nHIGHLIGHTS:\n- a\nINSIGHTS:\n- b'
        calls = []

        def fake(url, key, model, system, data):
            calls.append(url)
            if 'openai.com' in url:
                raise RuntimeError('answered 429')
            yield good
        env = {'OPENAI_KEY': 'o', 'GROQ_KEY': 'g'}
        with mock.patch.dict(os.environ, env), mock.patch.object(insights, '_stream', fake), mock.patch.object(insights, 'payload', return_value={}):
            evs = list(insights.generate_stream('funnel', [], 30))
        self.assertEqual([e['t'] for e in evs], ['reset', 'delta', 'done'])
        self.assertEqual(evs[-1]['provider'], 'Groq')
        self.assertEqual(len(calls), 2)


class OutreachTests(Base):
    def test_campaign_flow_and_ticks(self):
        from .models import Campaign, CampaignPerson, CampaignStep, StepDone
        r = self.client.post(reverse('pipeline:outreach_create'), {'name': 'PEGS follow-ups', 'tag': 'hiring', 'brief': 'Say hi'})
        c = Campaign.objects.get(name='PEGS follow-ups')
        self.assertRedirects(r, reverse('pipeline:outreach_detail', args=[c.pk]))
        self.assertEqual((c.tag, c.tag_label), ('hiring', 'Hiring outreach'))
        for kind in ('li_connect', 'email', 'bogus'):
            self.client.post(reverse('pipeline:outreach_step', args=[c.pk]), {'kind': kind, 'subject': 'Hello', 'note': 'Copy here', 'wait_days': '2'})
        steps = list(c.steps.all())
        self.assertEqual([s.kind for s in steps], ['li_connect', 'email'])  # an unknown kind is ignored
        self.assertEqual(steps[0].subject, '')  # only email steps keep a subject
        self.assertEqual(steps[1].subject, 'Hello')
        self.client.post(reverse('pipeline:outreach_people', args=[c.pk]),
                         {'people': 'Jane Doe | Director, BD | Acme Bio | jane@acme.com | linkedin.com/in/jane | +1 555 123 4567\nSolo Name\n\n'})
        jane = c.people.get(name='Jane Doe')
        self.assertEqual((jane.title, jane.company, jane.email, jane.linkedin_url, jane.phone),
                         ('Director, BD', 'Acme Bio', 'jane@acme.com', 'https://linkedin.com/in/jane', '+1 555 123 4567'))
        self.assertEqual(c.people.count(), 2)
        url = reverse('pipeline:outreach_toggle', args=[c.pk])
        import json
        r = self.client.post(url, {'changes': json.dumps([{'person': jane.pk, 'step': steps[0].pk, 'on': True},
                                                          {'person': jane.pk, 'step': steps[1].pk, 'on': True}])})
        self.assertEqual(r.json(), {'saved': 2})
        self.assertEqual(StepDone.objects.count(), 2)
        page = self.client.get(reverse('pipeline:outreach_detail', args=[c.pk]))
        self.assertContains(page, 'is-done')
        self.assertContains(page, 'LinkedIn Connect Request')
        self.assertContains(page, 'href="mailto:jane@acme.com"')
        self.assertContains(page, 'href="tel:+15551234567"')
        self.client.post(url, {'changes': json.dumps([{'person': jane.pk, 'step': steps[0].pk, 'on': False},
                                                      {'person': jane.pk, 'step': steps[1].pk, 'on': False}])})
        self.assertFalse(StepDone.objects.exists())
        other = Campaign.objects.create(name='Other')
        foreign = CampaignStep.objects.create(campaign=other, kind='call')
        self.client.post(url, {'changes': json.dumps([{'person': jane.pk, 'step': foreign.pk, 'on': True}])})  # a step from another campaign
        self.assertFalse(StepDone.objects.exists())
        self.client.post(reverse('pipeline:outreach_step_move', args=[c.pk, steps[1].pk]), {'dir': 'up'})
        self.assertEqual([s.kind for s in c.steps.all()], ['email', 'li_connect'])
        lst = self.client.get(reverse('pipeline:outreach') + '?tag=hiring')
        self.assertContains(lst, 'PEGS follow-ups')
        self.assertNotContains(lst, 'class="t-h3 ot__name">Other')
        self.client.post(reverse('pipeline:outreach_delete', args=[c.pk]))
        self.assertFalse(CampaignPerson.objects.filter(campaign_id=c.pk).exists())

    def test_seed_preloads_the_campaigns_and_is_safe_to_rerun(self):
        from django.core.management import CommandError, call_command
        from .models import Campaign
        try:  # seed_* commands and the people they load are kept out of git, so a clean checkout does not have them
            call_command('seed_outreach', stdout=__import__('io').StringIO())
        except CommandError:
            self.skipTest('seed_outreach is not in this checkout')
        call_command('seed_outreach', stdout=__import__('io').StringIO())
        by = {c.name: c for c in Campaign.objects.all()}
        self.assertEqual(len(by), 11)
        ddf = by['DDF Summit follow-up']
        self.assertEqual((ddf.steps.count(), ddf.people.count(), ddf.tag), (7, 18, 'gtm'))
        self.assertIn('great meeting you at DDF Summit', ddf.steps.first().subject)
        self.assertEqual(by['Bioprocessing Summit follow-up'].people.count(), 42)
        self.assertEqual(by['CDMO Live follow-up'].people.count(), 20)
        self.assertEqual(by['Contract Pharma follow-up'].people.count(), 16)
        adv = by['Advisor follow-ups']
        self.assertEqual(adv.people.count(), 14)
        self.assertTrue(adv.people.get(name='Rob Rigney').email)
        self.assertEqual(by['How to use Guides'].people.count(), 157)
        self.assertEqual({p.company for p in by['Demo stats + extended access outreach'].people.all()}, {'Apoha'})
        self.assertEqual(sorted(c.tag for c in by.values()).count('hiring'), 4)
        ddf.people.first().delete()
        call_command('seed_outreach', stdout=__import__('io').StringIO())
        self.assertEqual(ddf.people.count(), 17)  # a campaign with content is not reseeded


class DigestEmailTests(Base):
    def test_digest_lists_accounts_over_25_and_the_ten_newest_open_actions(self):
        from unittest import mock
        from . import digest_email
        hot = Account.objects.create(name='HotCo', domain='hot.com')
        for n in range(1, 7):  # four 5% stages and two 10% stages: 40%
            StageProgress.objects.filter(account=hot, stage=n).update(done=True)
        cold = Account.objects.create(name='ColdCo', domain='cold.com')
        client = Account.objects.create(name='ClientCo', domain='client.com')
        StageProgress.objects.filter(account=client).update(done=True)  # every stage done: already a client
        Task.objects.create(account=client, title='Client chore')
        for i in range(12):
            Task.objects.create(account=hot, title='Action %d' % i)
        Task.objects.create(account=hot, title='Finished one', done=True)
        data = digest_email.gather()
        self.assertEqual(len(data['tasks']), 10)
        self.assertEqual(data['tasks'][0].title, 'Action 11')  # newest first
        subject, html, text = digest_email.render(data, 'Sam Lee')
        self.assertIn('HotCo', html)
        self.assertNotIn('ColdCo', html)
        self.assertNotIn('ClientCo', html)
        self.assertNotIn('Client chore', html)
        self.assertIn('/accounts/%d/' % hot.pk, html)
        self.assertIn('https://lt-pipeline.vercel.app/actions/', html)
        self.assertIn('Hi Sam', html)
        self.assertNotIn('Finished one', html)
        sent = []
        with mock.patch.object(digest_email, 'send', side_effect=lambda *a: sent.append(a[0]) or 'id'):
            DigestRecipient.objects.create(email='a@x.com')
            DigestRecipient.objects.create(email='b@x.com', active=False)
            self.assertEqual([r[0] for r in digest_email.send_digest()], ['a@x.com'])  # inactive people are skipped
            digest_email.send_digest(['test@x.com'])
        self.assertEqual(sent, ['a@x.com', 'test@x.com'])

    def test_cron_endpoint_needs_the_secret_and_sends_to_active_recipients(self):
        from unittest import mock
        from . import digest_email
        url = reverse('pipeline:digest_cron')
        DigestRecipient.objects.create(email='a@x.com', name='Ann')
        DigestRecipient.objects.create(email='off@x.com', active=False)
        with mock.patch.dict('os.environ', {'CRON_SECRET': ''}):
            self.assertEqual(self.client.get(url).status_code, 404)  # no secret configured: the route does not exist
        with mock.patch.dict('os.environ', {'CRON_SECRET': 's3cret'}), mock.patch.object(digest_email, 'send', return_value='id') as send:
            self.assertEqual(self.client.get(url).status_code, 401)
            self.assertEqual(self.client.get(url, HTTP_AUTHORIZATION='Bearer wrong').status_code, 401)
            r = self.client.get(url, HTTP_AUTHORIZATION='Bearer s3cret')
            self.assertEqual((r.status_code, r.json()['sent']), (200, ['a@x.com']))
            self.assertEqual(send.call_count, 1)


class InternalDocTests(Base):
    def test_upload_view_sandbox_and_delete(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from .models import InternalDoc
        page = '<!doctype html><title>x</title><h1>Plan body</h1><script>1</script>'
        r = self.client.post(reverse('pipeline:doc_create'), {'file': SimpleUploadedFile('My plan.html', page.encode()), 'note': 'a line'})
        doc = InternalDoc.objects.get()
        self.assertRedirects(r, reverse('pipeline:doc_view', args=[doc.pk]))
        self.assertEqual((doc.title, doc.note), ('My plan', 'a line'))  # the title falls back to the file name
        lst = self.client.get(reverse('pipeline:docs'))
        self.assertContains(lst, 'My plan')
        self.assertContains(lst, 'doc__file')
        self.assertContains(self.client.get(reverse('pipeline:doc_view', args=[doc.pk])), reverse('pipeline:doc_raw', args=[doc.pk]))
        raw = self.client.get(reverse('pipeline:doc_raw', args=[doc.pk]))
        self.assertContains(raw, 'Plan body')
        self.assertIn('sandbox allow-scripts', raw['Content-Security-Policy'])  # the doc cannot reach our cookies
        self.assertEqual(self.client.post(reverse('pipeline:doc_create'), {'title': 'Empty'}).status_code, 302)
        self.assertEqual(InternalDoc.objects.count(), 1)  # nothing to save without HTML
        self.client.post(reverse('pipeline:doc_delete', args=[doc.pk]))
        self.assertFalse(InternalDoc.objects.exists())


class EmailAliasTests(TestCase):
    def test_a_personal_address_can_be_tied_to_an_account(self):
        from unittest import mock
        from . import posthog
        neuland = Account.objects.create(name='Neuland', domain='neulandlabs.com')
        by_domain = posthog.by_domain_of([neuland])
        self.assertIsNone(posthog.match_account('person@gmail.com', by_domain))
        with mock.patch.dict(posthog.EMAIL_ALIASES, {'person@gmail.com': 'neulandlabs.com'}):
            self.assertEqual(posthog.match_account('person@gmail.com', by_domain), neuland)
            self.assertEqual(posthog.match_account('Person@Gmail.com', by_domain), neuland)  # case does not matter
            self.assertIsNone(posthog.match_account('someone.else@gmail.com', by_domain))  # other gmail users stay unmatched


class UsageDigestTests(TestCase):
    def data(self, rows, recordings=()):
        from pipeline import usage_digest_email as ud
        now = datetime.datetime(2026, 3, 10, 7, 0, tzinfo=datetime.timezone.utc)
        accounts = [Account.objects.create(name='Acme <Labs>', domain='acme.com')]
        recs = [dict(r, start=now - datetime.timedelta(hours=r.pop('hours'))) for r in [dict(x) for x in recordings]]
        return ud, ud.build([(r[0], r[0], *r[1:]) for r in rows], recs, accounts, now)

    def test_numbers_compare_the_last_two_days_and_name_accounts(self):
        ud, data = self.data([
            (0, 'jane@acme.com', 'Jane', 'outreach:email_used', 3),
            (0, 'jane@acme.com', 'Jane', '$rageclick', 2),
            (0, 'sam@gmail.com', 'Sam', '$pageview', 4),
            (1, 'jane@acme.com', 'Jane', 'workspace:created', 1),
            (3, 'old@zeta.com', 'Old', '$pageview', 1),
        ])
        self.assertEqual(data['stats']['users'], {'value': 2, 'delta': 1})
        self.assertEqual(data['stats']['actions'], {'value': 3, 'delta': 2})
        self.assertEqual([o['name'] for o in data['accounts']], ['Acme <Labs>', 'sam (personal email)'])
        self.assertEqual(data['quiet'], ['zeta.com'])
        self.assertTrue(any('Rage clicks' in text and attention for text, attention in data['highlights']))
        subject, html, text = ud.render(data)
        self.assertIn('2 users, 3 actions', subject)
        self.assertIn('Acme &lt;Labs&gt;', html)
        self.assertNotIn('<Labs>', html)

    def test_key_sessions_are_from_the_last_day_and_at_most_two_per_account(self):
        def rec(i, hours, active=300):
            return {'id': str(i), 'hours': hours, 'email': 'jane@acme.com', 'name': 'Jane', 'url': 'https://replay/%d' % i, 'did': ['Sent an email'],
                    'active': active, 'dur': 600, 'rage': 0, 'areas': ['Home'], 'marks': [{'at': 100.0, 'kind': 'act'}], 'title': 'Sent an email'}
        ud, data = self.data([(0, 'jane@acme.com', 'Jane', 'outreach:email_used', 1)],
                             [rec(1, 2, 900), rec(2, 3, 600), rec(3, 4, 100), rec(4, 40, 5000)])
        self.assertEqual([s['id'] for s in data['sessions']], ['1', '2'])
        self.assertEqual(data['stats']['sessions'], {'value': 3, 'delta': 2})
        self.assertIn('https://replay/1', ud.render(data)[1])

    def test_the_week_is_the_last_seven_calendar_days(self):
        ud, data = self.data([
            (0, 'jane@acme.com', 'Jane', 'outreach:email_used', 2),   # today: in the 24 hours, not yet in the week
            (1, 'jane@acme.com', 'Jane', 'outreach:email_used', 5),
            (4, 'jane@acme.com', 'Jane', 'outreach:email_used', 1),
            (7, 'sam@zeta.com', 'Sam', '$pageview', 1),
            (8, 'old@zeta.com', 'Old', 'workspace:created', 3),
            (15, 'ancient@acme.com', 'A', 'workspace:created', 9),
        ])
        self.assertEqual(data['week_stats']['users'], {'value': 2, 'delta': 1})
        self.assertEqual(data['week_stats']['actions'], {'value': 6, 'delta': 3})
        self.assertEqual([(o['name'], o['actions'], o['active_days']) for o in data['week_accounts']], [('Acme <Labs>', 6, 2), ('zeta.com', 0, 1)])
        self.assertEqual([(d['label'], d['date'].day, d['actions']) for d in (data['week'][0], data['week'][-1])], [('Tue', 3, 0), ('Mon', 9, 5)])
        self.assertEqual(data['stats']['actions']['value'], 2)
        html = ud.render(data)[1]
        self.assertIn('Active 2 of 7 days', html)
        self.assertIn('Mon 9', html)

    def test_a_quiet_day_still_renders(self):
        ud, data = self.data([])
        self.assertIn('No client activity', ud.render(data)[1])


class UsageExclusionTests(TestCase):
    def setUp(self):
        from pipeline.models import UsageExclusion
        UsageExclusion.objects.create(email=' Tester@Gmail.com ')

    def queries(self, call):
        from unittest import mock
        from django.core.cache import cache
        from pipeline import posthog
        cache.clear()
        with mock.patch.object(posthog, 'hql', return_value=[]) as hql:
            call()
        cache.clear()
        return [c.args[0] for c in hql.call_args_list]

    def test_every_usage_query_leaves_the_address_out(self):
        from pipeline import digests, funnel, posthog, usage_digest_email
        calls = [lambda: posthog.usage(7), lambda: posthog.recordings(7), lambda: posthog.live([]), lambda: funnel.users(7),
                 lambda: funnel.sessions(7), lambda: digests.data(7), usage_digest_email.event_rows, lambda: posthog.user_log('jane@acme.com', 7)]
        for i, call in enumerate(calls[:-1]):
            sent = self.queries(call)
            self.assertTrue(sent, i)
            for q in sent:
                self.assertIn("NOT IN ('tester@gmail.com')", q, i)

    def test_their_own_log_is_empty(self):
        from pipeline import posthog
        self.assertEqual(self.queries(lambda: posthog.user_log('TESTER@gmail.com', 7)), [])


class UsageAliasTests(TestCase):
    def test_a_linked_personal_address_counts_under_its_account(self):
        from pipeline import posthog
        from pipeline.models import UsageAlias
        acme = Account.objects.create(name='Acme', domain='acme.com')
        UsageAlias.objects.create(email=' Pat@Gmail.com ', account=acme)
        by_domain = posthog.by_domain_of(Account.objects.all())
        self.assertEqual(posthog.match_account('PAT@gmail.com', by_domain), acme)
        self.assertEqual(posthog.match_account('jane@acme.com', by_domain), acme)
        self.assertIsNone(posthog.match_account('someone@gmail.com', by_domain))


class UsageDigestCronTests(TestCase):
    def setUp(self):
        from pipeline.models import UsageDigestRecipient
        UsageDigestRecipient.objects.create(email='a@x.com')
        UsageDigestRecipient.objects.create(email='paused@x.com', active=False)

    def call(self, secret='s3cret'):
        return self.client.get('/usage/digest/cron/', HTTP_AUTHORIZATION='Bearer ' + secret)

    def test_sends_once_a_day_to_active_recipients_only_with_the_secret(self):
        from unittest import mock
        from pipeline import usage_digest_email as ud
        with mock.patch.dict('os.environ', {'CRON_SECRET': 's3cret'}), mock.patch.object(ud, 'gather', return_value={}), \
                mock.patch.object(ud, 'render', return_value=('s', 'h', 't')), mock.patch.object(ud, 'send', return_value='id') as send:
            self.assertEqual(self.call('wrong').status_code, 401)
            self.assertEqual(self.call().json()['sent'], ['a@x.com'])
            self.assertEqual(self.call().json()['sent'], [])
        self.assertEqual([c.args[0] for c in send.call_args_list], ['a@x.com'])

    def test_a_failed_send_can_be_retried(self):
        from unittest import mock
        from pipeline import usage_digest_email as ud
        with mock.patch.dict('os.environ', {'CRON_SECRET': 's3cret'}), mock.patch.object(ud, 'gather', return_value={}), \
                mock.patch.object(ud, 'render', return_value=('s', 'h', 't')), mock.patch.object(ud, 'send', side_effect=ud.SendError('down')):
            self.assertEqual(self.call().status_code, 502)
        self.assertIsNone(__import__('pipeline.models').models.UsageDigestRecipient.objects.get(email='a@x.com').last_sent_on)

    def test_without_a_secret_the_route_does_not_exist(self):
        from unittest import mock
        with mock.patch.dict('os.environ', {'CRON_SECRET': ''}):
            self.assertEqual(self.call().status_code, 404)


class FeatureTrackTests(Base):
    url = '/usage/features/'

    def setUp(self):
        super().setUp()
        from .models import FeatureGoal
        self.g0, self.g2 = FeatureGoal.objects.get(code='G0'), FeatureGoal.objects.get(code='G2')

    def post(self, **extra):
        data = {'title': 'Chat Latency', 'area': '__new__', 'new_area': 'Agent Infrastructure', 'priority': 'high', 'status': 'not_started',
                'design_status': 'queued', 'dev_status': 'queued', 'qa_status': 'queued'}
        data.update(extra)
        return self.client.post('/usage/features/save/', data)

    def test_goals_come_with_the_database_and_the_page_needs_a_sign_in(self):
        from .models import FeatureGoal
        self.assertEqual(list(FeatureGoal.objects.values_list('code', flat=True)), ['G0', 'G1', 'G2', 'G3', 'G4', 'G5', 'G6'])
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 302)

    def test_empty_page_and_the_dialog_asks_everything(self):
        page = self.client.get(self.url)
        self.assertContains(page, 'No features yet')
        for label in ('Feature', 'Area', 'Priority', 'Goals it serves', 'Effort (person-days)', 'Status', 'Genesis / problem statement', 'Details',
                      'Success metrics / KPIs', 'Requested by / source', 'Owner', 'Implementation start', 'Expected release', 'Dependencies',
                      'Risks / constraints', 'Design status', 'Development status', 'QA status', 'Blocked', 'Blocker notes', 'Reach', 'Impact',
                      'Confidence', 'Actual release', 'Post-release review', 'Impact assessment', 'Communicated to the user', 'Iteration needed',
                      'Next steps'):
            self.assertContains(page, label)
        for dropdown in ('Under Development', 'Partially Done', 'On Hold', 'In-Review', 'Paid User', 'PostHog', '90%', 'G3: Enterprise Readiness'):
            self.assertContains(page, dropdown)

    def test_add_a_feature_then_edit_and_delete_it(self):
        from .models import Feature
        r = self.post(goals=[self.g0.pk, self.g2.pk], effort_days='3', reach='90', impact='medium', confidence='medium', owner=User.objects.get().pk)
        self.assertRedirects(r, self.url, fetch_redirect_response=False)
        f = Feature.objects.get()
        self.assertEqual((f.title, f.area, f.priority, f.score), ('Chat Latency', 'Agent Infrastructure', 'high', 1.2))
        self.assertEqual(set(f.goals.all()), {self.g0, self.g2})
        page = self.client.get(self.url)
        self.assertContains(page, 'Chat Latency')
        self.assertContains(page, 'Effort still open')
        self.post(id=f.pk, status='live', title='  Chat   Latency v2 ')
        f.refresh_from_db()
        self.assertEqual((f.status, f.title, f.goals.count()), ('live', 'Chat Latency v2', 0))  # a save replaces the goals sent
        self.assertEqual(Feature.objects.count(), 1)
        self.assertRedirects(self.client.post('/usage/features/%d/delete/' % f.pk), self.url, fetch_redirect_response=False)
        self.assertFalse(Feature.objects.exists())

    def test_the_score_is_reach_times_impact_times_confidence_over_effort(self):
        from .models import Feature
        f = Feature(title='x', area='y', reach=90, impact='high', confidence='high', effort_days=10)
        self.assertEqual(f.score, 0.8)  # All Companies v1: Map, from the roadmap sheet
        f.reach, f.impact, f.confidence, f.effort_days = 50, 'medium', 'high', 7
        self.assertEqual(f.score, 0.4)
        f.effort_days = None
        self.assertIsNone(f.score)
        f.effort_days, f.impact = 2, ''
        self.assertIsNone(f.score)

    def test_required_fields_and_bad_values_are_refused_and_the_dialog_reopens(self):
        from .models import Feature
        r = self.post(title='', area='')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'data-open-on-load')
        self.assertContains(r, 'This field is required')
        for bad in ({'priority': ''}, {'status': 'nope'}, {'effort_days': '-1'}, {'reach': '60'}, {'impact': 'huge'}, {'owner': '99999'},
                    {'start_date': '2026-12-10', 'expected_release': '2026-12-01'}, {'design_status': 'done'}):
            self.assertEqual(self.post(**bad).status_code, 200, bad)
        self.assertFalse(Feature.objects.exists())

    def test_blocker_notes_are_dropped_when_not_blocked(self):
        from .models import Feature
        self.post(blocked='on', blocker_notes='Waiting on data')
        self.assertEqual(Feature.objects.get().blocker_notes, 'Waiting on data')
        self.post(id=Feature.objects.get().pk, blocker_notes='stale')
        f = Feature.objects.get()
        self.assertEqual((f.blocked, f.blocker_notes), (False, ''))

    def test_every_view_renders_with_features_in_every_state(self):
        from .models import Feature
        today = datetime.date.today()
        for i, (status, priority) in enumerate([('live', 'high'), ('under_development', 'medium'), ('partially_done', 'low'), ('on_hold', ''), ('not_started', 'high')]):
            f = Feature.objects.create(title='F%d' % i, area='Area %d' % (i % 2), priority=priority, status=status, effort_days=i + 1, reach=90, impact='high',
                                       confidence='medium', start_date=today - datetime.timedelta(days=10 * i),
                                       expected_release=today + datetime.timedelta(days=5 - 20 * i), blocked=i == 1)
            f.goals.add(self.g0)
        Feature.objects.create(title='Undated', area='Area 0', priority='low')
        page = self.client.get(self.url)
        self.assertEqual(page.status_code, 200)
        for text in ('F0', 'F4', 'Undated', 'Blocked', 'ft-dot', 'ft-tl__bar', 'G0: Prevent Churn', 'No goal yet', 'Area 1', 'feature without dates'):
            self.assertContains(page, text)

    def test_feature_track_is_in_the_sidebar_not_the_usage_tabs(self):
        self.assertContains(self.client.get(self.url), 'aria-current="page"', count=1)  # only the Feature track item is current
        self.assertContains(self.client.get('/usage/'), 'href="/usage/features/"', count=1)  # the sidebar link; no tab in the usage bar

    def test_features_sort_live_last_then_priority_goals_score_status_stages_title(self):
        from .feature_views import sort_key
        from .models import Feature, FeatureGoal
        g0, g1 = FeatureGoal.objects.get_or_create(code='G0', defaults={'name': 'a'})[0], FeatureGoal.objects.get_or_create(code='G1', defaults={'name': 'b'})[0]

        def make(title, goal=None, **kw):
            f = Feature.objects.create(title=title, area='x', **kw)
            if goal:
                f.goals.add(goal)
            return f
        scored = dict(reach=90, impact='high', confidence='high')
        make('live high', g0, priority='high', status='live')
        make('low goal', g0, priority='low')
        make('high no goal', priority='high')
        make('high G1', g1, priority='high')
        make('high G0 low score', g0, priority='high', effort_days=10, **scored)
        make('high G0 top score', g0, priority='high', effort_days=1, **scored)
        make('high G0 unscored B', g0, priority='high', status='under_development')
        make('high G0 unscored A', g0, priority='high', status='partially_done')
        make('high G0 unscored C', g0, priority='high', status='under_development', dev_status='in_review')
        make('high G0 unscored D', g0, priority='high', status='under_development')
        order = [f.title for f in sorted(Feature.objects.prefetch_related('goals'), key=sort_key)]
        self.assertEqual(order, ['high G0 top score', 'high G0 low score', 'high G0 unscored A', 'high G0 unscored C', 'high G0 unscored B',
                                 'high G0 unscored D', 'high G1', 'high no goal', 'low goal', 'live high'])

    def test_area_is_picked_from_existing_ones_or_added_new(self):
        from .models import Feature
        Feature.objects.create(title='a', area='Copilot')
        page = self.client.get(self.url).content.decode()
        self.assertIn('<option value="Copilot">Copilot</option>', page)
        self.assertLess(page.index('<option value="Copilot">'), page.index('<option value="__new__">'))
        self.assertEqual(self.post(area='Made up').status_code, 200)  # not in the list, not Add new
        self.assertEqual(Feature.objects.count(), 1)
        self.assertEqual(self.post(title='b', area='Copilot', new_area='ignored').status_code, 302)
        self.assertEqual(Feature.objects.get(title='b').area, 'Copilot')
        r = self.post(title='c', area='__new__', new_area='  ')
        self.assertContains(r, 'Type the new area name')
        self.assertEqual(self.post(title='d', area='__new__', new_area='  copilot ').status_code, 302)  # same as an existing one: reuse it
        self.assertEqual(Feature.objects.get(title='d').area, 'Copilot')
        self.assertEqual(self.post(title='e', area='__new__', new_area='Brand new').status_code, 302)
        self.assertEqual(Feature.objects.get(title='e').area, 'Brand new')
        self.assertIn('<option value="Brand new">', self.client.get(self.url).content.decode())

    def test_area_rename_migration(self):
        import importlib
        from .models import Feature
        mig = importlib.import_module('pipeline.migrations.0020_feature_area_names')
        for i, a in enumerate(['UI', 'Chat Agent', 'Signals Expansion', 'Signals Enhancement', 'Organizations Search', 'Decision Maker',
                               'People Profiling Agent', 'Outreach', 'Dashboards']):
            Feature.objects.create(title='f%d' % i, area=a)
        from django.apps import apps
        mig.rename_areas(apps, None)
        self.assertEqual(sorted(set(Feature.objects.values_list('area', flat=True))),
                         ['Copilot', 'Dashboards', 'Decision Maker Agents & Outreach tools', 'Organizations Database',
                          'Signals Expansion & Enhancement', 'UI improvements'])


class DemoTests(Base):
    def test_needs_a_sign_in_and_home_opens_the_first_segment(self):
        self.assertRedirects(self.client.get('/demo-classic/'), '/demo-classic/finding-opportunities/')
        self.client.logout()
        self.assertEqual(self.client.get('/demo-classic/finding-opportunities/').status_code, 302)

    def test_every_segment_has_the_sidebar_a_demo_view_and_its_steps_on_the_right(self):
        from .demo_content import SEGMENTS
        self.assertEqual(len(SEGMENTS), 7)
        for s in SEGMENTS:
            page = self.client.get('/demo-classic/%s/' % s['slug'])
            self.assertNotContains(page, 'Copilot messages')
            self.assertContains(page, 'aria-label="Demo view"')
            self.assertContains(page, 'aria-current="page"', count=2)  # the sidebar item and its small-screen tab
            for other in SEGMENTS:
                self.assertContains(page, '/demo-classic/%s/' % other['slug'])
            for step in s['steps']:
                self.assertContains(page, step.replace('&', '&amp;'))  # in the steps list, and in the demo view until its screen is built

    def test_unknown_segment_is_404_and_the_main_sidebar_links_to_the_demo(self):
        self.assertEqual(self.client.get('/demo-classic/nope/').status_code, 404)
        self.assertContains(self.client.get('/'), 'href="/demo/"')

    def test_finding_opportunities_step_one_shows_the_companies_table_with_filters(self):
        from .demo_data import COMPANIES
        page = self.client.get('/demo-classic/finding-opportunities/')
        self.assertEqual(len(COMPANIES), 6)
        for c in COMPANIES:
            self.assertContains(page, c['name'])
            self.assertContains(page, c['country'])
            self.assertContains(page, 'Meets %d of %d fit criteria' % (sum(f['ok'] for f in c['fit']), len(c['fit'])))
        for header in ('Company Name', 'Company Fit', 'Region', 'Country'):
            self.assertContains(page, '>%s</th>' % header)
        for f in ('geo', 'fit', 'mod'):
            self.assertContains(page, 'data-dt-filter="%s"' % f)
        self.assertContains(page, 'data-dt-detail', count=6 + 20)  # every row opens to its assessment: this table's six, and step 2's results
        self.assertContains(page, COMPANIES[2]['fit'][0]['why'])
        self.assertContains(page, 'data-fit="partial"')  # at least one company that does not meet every criterion
        self.assertContains(page, 'data-fit="strong"')
        self.assertNotContains(self.client.get('/demo-classic/deal-intelligence/'), 'data-dt-row')  # other segments keep their placeholders

    def test_step_two_has_the_prompts_and_step_three_the_company_in_view(self):
        from .demo_data import COMPANIES, PROMPTS
        page = self.client.get('/demo-classic/finding-opportunities/')
        self.assertContains(page, 'Novel Biologics Workspace')
        self.assertContains(page, 'data-ws-prompt=', count=len(PROMPTS))
        self.assertContains(page, 'Recommended For You')
        for p in PROMPTS:
            self.assertContains(page, 'data-text="%s"' % p['text'])
            self.assertTrue(p['companies'])
        self.assertContains(page, 'data-ws-result=', count=len(PROMPTS))
        self.assertContains(page, 'data-dt-row', count=len(COMPANIES) + sum(len(p['companies']) for p in PROMPTS))
        self.assertContains(page, 'data-ft-panel=', count=len(COMPANIES))  # step 3: one panel per company, one shown
        self.assertContains(page, 'data-ft-row=', count=len(COMPANIES))

    def test_step_four_shows_decision_makers_and_every_screen_ends_with_its_button_and_the_bar(self):
        from .demo_data import DECISION_MAKERS
        page = self.client.get('/demo-classic/finding-opportunities/')
        # step 4 is one company, searched for decision makers, with five of them listed
        self.assertContains(page, 'data-demo-contacts')
        self.assertContains(page, 'data-dc-card', count=5)
        self.assertContains(page, 'data-dc-warm', count=2)  # two of them carry a "who on your team knows them" callout
        self.assertContains(page, 'is connected to')
        self.assertContains(page, 'Write outreach')
        self.assertNotContains(page, 'class="dt__box"')  # no checkboxes in the tables
        self.assertContains(page, 'Search fit')
        for label, goes_to in (('Show me more companies like this', 2), ('Tell me why these companies fit', 3), ('Find the decision makers', 4), ('Draft outreach', 5)):
            self.assertContains(page, 'data-goto-step="%d">%s' % (goes_to, label))
        self.assertContains(page, 'href="https://app.lunartree.bio"')
        self.assertContains(page, 'Go to BioLens for Acme CDMO')
        self.assertContains(self.client.get('/demo-classic/deal-intelligence/'), 'Go to BioLens for Acme CDMO')  # the bar is on every segment

    def test_step_four_groups_start_collapsed_with_dummy_contacts_and_step_five_drafts_the_email(self):
        import json
        import re
        from .demo_data import DECISION_MAKERS
        page = self.client.get('/demo-classic/finding-opportunities/')
        people = sum(c['total'] for c in DECISION_MAKERS)
        self.assertRegex(page.content.decode(), r'[a-z]\.[a-z]+@[a-z0-9.-]+\.[a-z]+')  # every contact carries a dummy email
        # every "Write outreach" leads to step 5, and so does the "Draft outreach" button
        self.assertContains(page, 'dm__btn dm__btn--write" data-goto-step="5"', count=5)
        # step 5: the composer and a drafted email for each person, embedded for the page to type out
        for hook in ('data-oc-company', 'data-oc-person', 'data-oc-email', 'data-oc-subject', 'data-oc-message', 'data-oc-instr', 'data-oc-copy', 'Further instructions', 'data-oc-sent'):
            self.assertContains(page, hook)
        raw = re.search(r'<script id="demo-outreach-data" type="application/json">(.*?)</script>', page.content.decode(), re.S).group(1)
        data = json.loads(raw)
        self.assertEqual(sum(len(c['people']) for c in data['companies']), people)
        one = data['companies'][0]['people'][0]
        self.assertIn(one['name'].split()[0].rstrip(','), one['draft']['body'].split('\n')[0])
        bodies = [p['draft']['body'] for c in data['companies'] for p in c['people']]
        self.assertEqual(len(bodies), len(set(bodies)))  # nobody gets the same email
        self.assertContains(page, 'data-oc-copy disabled>Send Email</button>')
        self.assertIn('Acme CDMO', one['draft']['body'])
        self.assertLess(len(one['draft']['short']), len(one['draft']['body']))

    def test_deal_intelligence_shows_signals_per_company_and_a_copilot_brief(self):
        import json
        import re
        from .demo_signals import SIGNAL_COMPANIES
        page = self.client.get('/demo-classic/deal-intelligence/')
        self.assertContains(page, 'data-sg-co=', count=len(SIGNAL_COMPANIES))
        self.assertContains(page, 'data-sg-panel=', count=len(SIGNAL_COMPANIES))
        self.assertContains(page, 'class="sg__item"', count=sum(len(c['signals']) for c in SIGNAL_COMPANIES))
        self.assertContains(page, '$60M financing closes')
        self.assertContains(page, 'data-goto-step="2">Give me a brief')
        for hook in ('data-demo-brief', 'data-cp-steps', 'data-cp-answer', 'data-cp-download', 'Download the brief'):
            self.assertContains(page, hook)
        raw = re.search(r'<script id="demo-brief-data" type="application/json">(.*?)</script>', page.content.decode(), re.S).group(1)
        data = json.loads(raw)
        self.assertEqual([c['name'] for c in data['companies']], [c['name'] for c in SIGNAL_COMPANIES])
        for c in data['companies']:
            self.assertTrue(c['response'] and c['bullets'] and c['fit'] and c['steps'])
            self.assertEqual(c['steps'][-1], 'Drafting the brief')
        self.assertTrue(any(c['contacts'] for c in data['companies']))

    def test_deal_intelligence_step_three_has_four_collapsible_emails_and_the_demo_has_no_back_button(self):
        page = self.client.get('/demo-classic/deal-intelligence/')
        self.assertContains(page, 'data-goto-step="3">Show me my Monday brief')
        self.assertContains(page, '<section class="em__row', count=4)
        for title in ('Monday Brief for Existing Accounts', 'New Pipeline Digest', 'Account Deep Dive', 'BioLens Newsletter'):
            self.assertContains(page, '<strong>%s</strong>' % title)
        self.assertContains(page, 'Your week: 4 opportunities need attention')
        self.assertContains(page, 'Why this matters to you')
        self.assertContains(page, 'Who should I reach out to?')
        self.assertContains(page, 'Intelligence updates')
        self.assertContains(page, 'aria-expanded="true" aria-controls="em-1"')  # the first email starts open, the rest closed
        self.assertContains(page, 'aria-expanded="false" aria-controls="em-2"')
        self.assertNotContains(page, 'Back to pipeline')

    def test_rfp_steps_show_opportunity_requirements_routing_and_tracking(self):
        from .demo_rfp import POST, REQS, ROUTES
        page = self.client.get('/demo-classic/rfp-build-and-tracking/')
        self.assertContains(page, 'Skelder ApS')
        self.assertContains(page, 'Account and Contact pushed')
        self.assertContains(page, 'data-rf-row=', count=len(REQS))
        self.assertContains(page, 'data-rf-item=', count=len(ROUTES))
        self.assertContains(page, 'data-rf-clar=', count=len(POST['clar']))
        self.assertContains(page, 'Bid decision memo')
        self.assertContains(page, 'Synced to Salesforce')
        for cta in ('Draft the RFP', 'Route the questions', 'Track the sponsor responses'):
            self.assertContains(page, cta)
        self.assertNotContains(page, 'Ashborne')

    def test_guide_pages(self):
        from .demo_content import SEGMENTS
        from .guide_content import GUIDE
        home = self.client.get('/guide/')
        self.assertContains(home, 'AI Coworkers that simplify CDMO BD')
        for s in SEGMENTS:
            self.assertEqual(len(GUIDE[s['slug']]['steps']), len(s['steps']))
            page = self.client.get('/guide/%s/' % s['slug'])
            self.assertEqual(page.status_code, 200)
            for step in s['steps']:
                self.assertContains(page, step.replace('&', '&amp;'))  # the steps read as written
            self.assertContains(page, 'data-step-panel="1"')
            self.assertNotIn('excellgene', page.content.decode().lower())  # shareable with anyone
        self.assertNotIn('excellgene', home.content.decode().lower())
        self.assertNotContains(home, 'Open the interactive demo')
        self.assertEqual(self.client.get('/guide/nope/').status_code, 404)
        self.assertContains(self.client.get('/demo-classic/conference-prep/'), '/demo/conference-prep/')
        self.assertContains(self.client.get('/demo/'), 'AI Coworkers that simplify CDMO BD')  # the guide is the demo
        self.assertContains(self.client.get('/demo/conference-prep/'), 'data-step-panel="1"')

    def test_the_demo_is_public_and_nothing_else_is(self):
        from .demo_content import SEGMENTS
        self.client.logout()
        for path in ['/demo/'] + ['/demo/%s/' % s['slug'] for s in SEGMENTS]:
            page = self.client.get(path)
            self.assertEqual(page.status_code, 200)
            self.assertEqual(page['X-Robots-Tag'], 'noindex, nofollow')
            for real in ('excellgene', 'uday', 'joeri', 'kilgour'):
                self.assertNotIn(real, page.content.decode().lower())
        for path in ('/', '/demo-classic/', '/demo-classic/finding-opportunities/', '/search.json', '/actions/', '/team-setups/'):
            self.assertEqual(self.client.get(path).status_code, 302)

    def test_insights_phases_and_trimmed_steps(self):
        from .demo_insights import REGIONS, TEAM, TRIALS
        page = self.client.get('/demo-classic/leadership-insights/')
        self.assertContains(page, 'data-demo-ins="market"')
        self.assertContains(page, 'data-demo-ins="team"')
        self.assertContains(page, 'data-demo-dash')
        self.assertContains(page, 'data-in-share')
        for t in TEAM:
            self.assertContains(page, t['name'])
        for r in REGIONS:
            self.assertContains(page, r['name'])
        self.assertContains(page, 'Build me a dashboard')
        self.assertNotContains(page, 'Leadership tracks both market shifts')
        self.assertContains(page, 'demo-phase--1')
        self.assertContains(page, 'demo-phase--2')
        crm = self.client.get('/demo-classic/crm-sync-and-integrations/')
        self.assertNotContains(crm, 'The CRM keeper syncs updates')
        from .demo_content import SEGMENTS
        self.assertEqual([s['phase'] for s in SEGMENTS], [1, 1, 1, 1, 2, 2, 2])

    def test_crm_sync_cards_and_crm_view(self):
        from .demo_crm import LOGOS, NEW_ACCOUNTS, STAGES
        page = self.client.get('/demo-classic/crm-sync-and-integrations/')
        self.assertContains(page, 'data-crm-add=', count=len(NEW_ACCOUNTS))
        for a in NEW_ACCOUNTS:
            self.assertContains(page, a['name'])
        self.assertContains(page, 'Add to Salesforce')
        self.assertContains(page, 'BioLens CRM Keeper')
        for s in STAGES:
            self.assertIn(s, page.content.decode())
        for l in LOGOS:
            self.assertContains(page, l['name'])
        self.assertContains(page, 'id="demo-crm-data"')
        self.assertNotContains(page, 'WuXi')

    def test_conference_prep_calendar_companies_and_meeting_brief(self):
        from .demo_conferences import CONFERENCES, CPHI_COMPANIES
        page = self.client.get('/demo-classic/conference-prep/')
        self.assertContains(page, 'data-cf-pick=', count=2)
        self.assertContains(page, 'BIO San Diego')
        self.assertContains(page, 'CPHI Milan')
        self.assertContains(page, 'data-cf-panel=', count=len(CONFERENCES))
        self.assertContains(page, 'data-cf-co=', count=sum(len(c['companies']) if 'companies' in c else 4 for c in CONFERENCES))
        for c in CPHI_COMPANIES:
            self.assertContains(page, c['name'])
        self.assertContains(page, 'data-goto-step="2">Show me who is attending')
        self.assertContains(page, 'data-goto-step="3">Prepare my meeting brief')
        self.assertContains(page, 'id="demo-conf-data"')
        self.assertContains(page, 'data-demo-meeting')

    def test_molecule_intelligence_lists_molecules_and_shows_a_profile_for_each(self):
        from .demo_molecules import MOLECULES
        page = self.client.get('/demo-classic/molecule-and-program-intelligence/')
        self.assertContains(page, 'data-mt-row=', count=len(MOLECULES))
        self.assertContains(page, 'data-mt-box', count=len(MOLECULES))
        self.assertContains(page, 'data-md-panel=', count=len(MOLECULES))
        self.assertContains(page, 'data-md-tab=', count=len(MOLECULES))
        for m in MOLECULES:
            self.assertContains(page, '<strong>%s</strong>' % m['name'])
        for header in ('Molecule', 'Status', 'Overall', 'Score', 'Decision', 'Product name', 'Product type'):
            self.assertContains(page, header)
        self.assertContains(page, 'data-goto-step="2">Show Details')
        for label in ('Opportunity Score', 'Product Profile', 'Dosage Form', 'Manufacturer', 'Development Stage', 'Regulatory Status', 'Target Population', 'Acme CDMO'):
            self.assertContains(page, label)
        for m in MOLECULES:
            self.assertEqual(len(m['profile']), 5)


class JtbdAndRequirementTests(Base):
    def test_feature_table_leads_with_jtbd_and_requirement_from(self):
        page = self.client.get(reverse('pipeline:features')).content.decode()
        self.assertLess(page.index('<th>JTBD</th>'), page.index('<th>Requirement from</th>'))
        self.assertLess(page.index('<th>Requirement from</th>'), page.index('<th>Priority</th>'))

    def test_a_feature_keeps_its_jtbds_and_the_accounts_it_came_from(self):
        from .models import Feature, FeatureJTBD
        self.assertEqual(FeatureJTBD.objects.count(), 28)
        j1, j6 = FeatureJTBD.objects.get(number=1), FeatureJTBD.objects.get(number=6)
        r = self.client.post(reverse('pipeline:feature_save'), {
            'title': 'Territory view', 'area': '__new__', 'new_area': 'Leads', 'priority': 'high', 'status': 'not_started',
            'design_status': 'queued', 'dev_status': 'queued', 'qa_status': 'queued',
            'jtbds': [j1.pk, j6.pk], 'requested_by': [self.account.pk]})
        self.assertEqual(r.status_code, 302)
        f = Feature.objects.get()
        self.assertEqual(sorted(f.jtbds.values_list('number', flat=True)), [1, 6])
        self.assertEqual(list(f.requested_by.all()), [self.account])
        page = self.client.get(reverse('pipeline:features'))
        self.assertContains(page, 'OneSource')
        self.assertContains(page, 'J6')

    def test_account_page_has_an_empty_jtbd_section_between_deal_and_thesis(self):
        self.finish_demo()
        page = self.client.get(reverse('pipeline:account_detail', args=[self.account.pk])).content.decode()
        self.assertLess(page.index('id="deal"'), page.index('id="jtbd"'))
        self.assertLess(page.index('id="jtbd"'), page.index('id="thesis"'))
        self.assertIn('Job to be done', page)
        self.assertIn('What they asked for', page)
        self.assertIn('J28', page)  # all 28 jobs are listed, asked about or not

    def test_an_ask_belongs_to_one_job_and_lands_in_the_actions(self):
        from .models import AccountRequirement, FeatureJTBD, Task
        self.finish_demo()
        j = FeatureJTBD.objects.get(number=12)
        r = self.client.post(reverse('pipeline:item_new', args=[self.account.pk, 'requirement']),
                             {'requirement': 'Prep a call brief in under a minute', 'job': j.pk})
        self.assertEqual(r.json()['ok'], True)
        req = AccountRequirement.objects.get()
        self.assertEqual(list(req.jtbds.all()), [j])
        self.assertEqual(req.task.title, 'J12: Prep a call brief in under a minute')
        self.assertEqual(Task.objects.filter(account=self.account).count(), 1)
        # ticking the ask ticks the action, and ticking the action ticks the ask
        self.client.post(reverse('pipeline:requirement_toggle', args=[self.account.pk, req.pk]))
        req.refresh_from_db(); req.task.refresh_from_db()
        self.assertTrue(req.done and req.task.done)
        self.client.post(reverse('pipeline:action_toggle', args=[self.account.pk, req.task.pk]))
        req.refresh_from_db()
        self.assertFalse(req.done)

    def test_the_pipeline_digest_skips_actions_made_from_asks(self):
        from . import digest_email
        from .models import AccountRequirement, FeatureJTBD, Task
        req = AccountRequirement.objects.create(account=self.account, requirement='Conference lists')
        req.jtbds.add(FeatureJTBD.objects.get(number=6))
        req.sync_task()
        Task.objects.create(account=self.account, title='Plain action')
        titles = [t.title for t in digest_email.gather()['tasks']]
        self.assertEqual(titles, ['Plain action'])

    def test_the_add_button_under_a_job_preselects_it(self):
        from .models import FeatureJTBD
        self.finish_demo()
        j = FeatureJTBD.objects.get(number=6)
        page = self.client.get(reverse('pipeline:item_new', args=[self.account.pk, 'requirement']) + '?job=%d' % j.pk).content.decode()
        self.assertIn('value="%d" selected' % j.pk, page)

    def test_requirement_can_be_edited_and_deleted(self):
        from .models import AccountRequirement
        req = AccountRequirement.objects.create(account=self.account, requirement='x')
        req.sync_task()
        from .models import FeatureJTBD, Task
        j = FeatureJTBD.objects.get(number=1)
        self.client.post(reverse('pipeline:item_edit', args=[self.account.pk, 'requirement', req.pk]), {'requirement': 'y', 'job': j.pk})
        req.refresh_from_db()
        self.assertEqual(req.requirement, 'y')
        self.assertEqual(req.task.title, 'J1: y')
        other = Task.objects.create(account=self.account, title='an action that is not an ask')
        self.client.post(reverse('pipeline:item_delete', args=[self.account.pk, 'requirement', req.pk]))
        self.assertFalse(AccountRequirement.objects.exists())
        self.assertEqual(list(Task.objects.values_list('pk', flat=True)), [other.pk])  # only the ask's own action goes


class UsageSidenavTests(Base):
    @override_settings(APP_MODE='usage')
    def test_sidebar_links_leave_the_feature_track_page(self):
        page = self.client.get(reverse('pipeline:features')).content.decode()
        self.assertNotIn('href="?days', page)
        self.assertIn(reverse('pipeline:usage') + '?days=30&tab=recordings', page.replace('&amp;', '&'))


class PendingActionsCostTests(Base):
    def test_panel_fetches_only_what_it_shows_and_dialogs_skip_it(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext
        Task.objects.create(account=self.account, title='Send deck', owner='Vedant')
        with CaptureQueriesContext(connection) as q:
            page = self.client.get(reverse('pipeline:account_detail', args=[self.account.pk]))
        self.assertContains(page, 'Send deck')
        task_sql = [x['sql'] for x in q.captured_queries if 'FROM "pipeline_task" INNER JOIN "pipeline_account"' in x['sql'] and '"done"' in x['sql']]
        self.assertEqual(len(task_sql), 1)
        self.assertIn('"pipeline_account"."name"', task_sql[0])
        self.assertNotIn('"pipeline_account"."why_buy"', task_sql[0])
        with CaptureQueriesContext(connection) as q:
            self.client.get(reverse('pipeline:item_new', args=[self.account.pk, 'action']))
        self.assertFalse([x for x in q.captured_queries if 'pipeline_task' in x['sql']])


class AccountPageLayoutTests(Base):
    SECTION_IDS = ('deal', 'next-actions', 'timeline-strip', 'path-block', 'jtbd', 'pilot', 'thesis', 'thesis-why', 'thesis-who', 'thesis-first',
                   'thesis-before', 'thesis-expand', 'thesis-path', 'thesis-whynot', 'company', 'overview', 'profile', 'icp', 'stages',
                   'meetings', 'timeline', 'emails', 'people', 'org-chart')
    PANELS = ('overview', 'jtbd', 'pilot', 'thesis', 'company', 'stages', 'meetings', 'timeline')

    def setUp(self):
        super().setUp()
        self.finish_demo()  # JTBD and Pilot only show once the demo is done

    def page(self):
        return self.client.get(reverse('pipeline:account_detail', args=[self.account.pk])).content.decode()

    def test_every_section_is_still_on_the_page_inside_a_tab(self):
        page = self.page()
        for panel in self.PANELS:
            self.assertIn('data-acct-tab="%s"' % panel, page)
            self.assertIn('data-acct-panel="%s"' % panel, page)
        for sid in self.SECTION_IDS:
            self.assertIn('id="%s"' % sid, page, sid)

    def test_tabs_keep_the_old_order_of_ideas(self):
        page = self.page()
        order = [page.index('data-acct-panel="%s"' % p) for p in self.PANELS]
        self.assertEqual(order, sorted(order))

    def test_edit_buttons_survive_the_move(self):
        from .models import MeetingNote, SentEmail, Task, TimelineEvent
        import datetime
        a = self.account
        Task.objects.create(account=a, title='Open one')
        Task.objects.create(account=a, title='Done one', done=True)
        m = MeetingNote.objects.create(account=a, title='Intro', held_on=datetime.date(2026, 1, 5))
        TimelineEvent.objects.create(account=a, date=datetime.date(2026, 1, 6), kind='email', text='Sent deck')
        SentEmail.objects.create(account=a, sent_on=datetime.date(2026, 1, 7), subject='Hello')
        page = self.page()
        for url_name, args in (('item_new', (a.pk, 'action')), ('item_new', (a.pk, 'meeting')), ('item_new', (a.pk, 'event')),
                               ('item_new', (a.pk, 'email')), ('item_new', (a.pk, 'requirement')), ('stage_edit', (a.pk, 1)),
                               ('meeting_part', (a.pk, m.pk, 'who')), ('edit_section', (a.pk, 'company')), ('edit_section', (a.pk, 'icp')),
                               ('edit_section', (a.pk, 'why')), ('edit_section', (a.pk, 'people')), ('edit_section', (a.pk, 'move'))):
            self.assertIn('data-edit-url="%s' % reverse('pipeline:' + url_name, args=args), page, url_name)  # the requirement one carries ?job=
        t = Task.objects.get(title='Done one')
        self.assertIn(reverse('pipeline:action_toggle', args=[a.pk, t.pk]), page)
        self.assertIn('Open one', page)
        self.assertIn('Done one', page)

    def test_done_actions_sit_under_a_disclosure_and_only_when_there_are_some(self):
        from .models import Task
        self.assertNotIn('class="action-done"', self.page())
        Task.objects.create(account=self.account, title='Open one')
        Task.objects.create(account=self.account, title='Done one', done=True)
        page = self.page()
        self.assertIn('class="action-done"', page)
        self.assertIn('Done <span class="mono">(1)</span>', page)

    def test_empty_meeting_parts_are_compact_and_filled_ones_are_not(self):
        from .models import MeetingNote
        MeetingNote.objects.create(account=self.account, title='Intro', who='Someone on the call')
        page = self.page()
        self.assertIn('part part--empty', page)
        self.assertIn('Someone on the call', page)
        self.assertEqual(page.count('class="part"'), 1)


class PilotAnswersTests(Base):
    FORMS = {
        'pilot_a': {'pilot_point_a': 'Two analysts scanning trials in spreadsheets'},
        'pilot_b': {'pilot_point_b': 'A maintained opportunity list reviewed weekly'},
        'pilot_metric': {'pilot_metric': 'Qualified opportunities per quarter'},
        'pilot_work': {'buying_first': 'Discovery, evidence, fit and monitoring'},
        'pilot_credits': {'expected_credits': 'Modelled at the agreed universe size'},
        'pilot_when': {'annual_date': '2027-03-01'},
        'pilot_cost': {'annual_value': '$60K to $100K'},
        'pilot_who': {'buyer': 'Commercial head\nCCO approves'},
    }

    def page(self):
        return self.client.get(reverse('pipeline:account_detail', args=[self.account.pk])).content.decode()

    def test_pilot_and_jtbd_tabs_wait_for_the_demo(self):
        before = self.page()
        for hidden in ('data-acct-tab="pilot"', 'data-acct-tab="jtbd"', 'id="pilot"', 'id="jtbd"', 'Pilot answers'):
            self.assertNotIn(hidden, before, hidden)
        self.assertFalse(self.account.demo_done)
        self.finish_demo()
        after = self.page()
        for shown in ('data-acct-tab="pilot"', 'data-acct-tab="jtbd"', 'id="pilot"', 'id="jtbd"', 'Pilot answers'):
            self.assertIn(shown, after, shown)
        self.assertLess(after.index('data-acct-tab="jtbd"'), after.index('data-acct-tab="pilot"'))
        self.assertLess(after.index('data-acct-tab="pilot"'), after.index('data-acct-tab="thesis"'))

    def test_every_account_starts_with_the_eight_questions_open(self):
        self.finish_demo()
        page = self.page()
        for q in ('What does point A look like?', 'What does point B look like?', 'Which metric should change?', 'What work will BioLens take on?',
                  'How will credits be consumed?', 'When is the production decision?', 'What does production cost if it works?',
                  'Which senior person makes that decision?'):
            self.assertIn(q, page, q)
        self.assertIn('0/8', page)
        self.assertIn('8 answers still open', page)
        self.assertEqual(len(self.account.pilot_answers()), 8)
        self.assertFalse(any(a['filled'] for a in self.account.pilot_answers()))

    def test_every_answer_can_be_given_and_counts_toward_eight(self):
        self.finish_demo()
        for key, data in self.FORMS.items():
            url = reverse('pipeline:edit_section', args=[self.account.pk, key])
            self.assertEqual(self.client.get(url).status_code, 200, key)
            r = self.client.post(url, data)
            self.assertTrue(r.json()['ok'], key)
            self.assertTrue(r.json()['anchor'].startswith('pilot-q'), key)
        self.account.refresh_from_db()
        self.assertTrue(all(a['filled'] for a in self.account.pilot_answers()))
        page = self.page()
        self.assertIn('8/8', page)
        self.assertIn('Every answer is in', page)
        self.assertIn('Mar 1, 2027', page)

    def test_answers_four_to_eight_are_the_same_fields_the_thesis_uses(self):
        self.finish_demo()
        self.client.post(reverse('pipeline:edit_section', args=[self.account.pk, 'pilot_work']), {'buying_first': 'A territory view'})
        self.client.post(reverse('pipeline:edit_section', args=[self.account.pk, 'pilot_who']), {'buyer': 'Jo Smith, VP'})
        self.account.refresh_from_db()
        self.assertEqual((self.account.buying_first, self.account.buyer), ('A territory view', 'Jo Smith, VP'))
        page = self.page()
        self.assertEqual(page.count('A territory view'), 2)  # in the thesis question and in the pilot answers
        self.assertEqual(page.count('Jo Smith, VP'), 2)  # in the deal snapshot and in the pilot answers

    def test_decision_date_and_cost_hints_when_only_a_prediction_or_deal_value_exists(self):
        self.finish_demo()
        self.account.deal_value = '$50K'
        self.account.save()
        answers = {a['num']: a for a in self.account.pilot_answers(self.account.schedule()[11])}
        self.assertFalse(answers[6]['filled'])
        self.assertIn('Predicted', answers[6]['hint'])
        self.assertTrue(answers[7]['filled'])
        self.assertEqual(answers[7]['raw'], '$50K')
        self.assertIn('deal value', answers[7]['hint'])

    def test_blank_and_spaces_do_not_count_as_answers(self):
        self.finish_demo()
        self.client.post(reverse('pipeline:edit_section', args=[self.account.pk, 'pilot_a']), {'pilot_point_a': '   '})
        self.account.refresh_from_db()
        self.assertFalse(self.account.pilot_answers()[0]['filled'])


class JtbdPriorityTests(Base):
    def setUp(self):
        super().setUp()
        from .models import AccountRequirement, FeatureJTBD
        self.j1 = FeatureJTBD.objects.get_or_create(number=1, defaults={'name': 'Find new leads'})[0]
        self.j2 = FeatureJTBD.objects.get_or_create(number=2, defaults={'name': 'Find more like these'})[0]
        self.client_acct = Account.objects.create(name='Paying Co', domain='paying.com')
        StageProgress.objects.filter(account=self.client_acct).update(done=True)
        for acct, js in ((self.account, [self.j1]), (self.client_acct, [self.j1, self.j2])):
            r = AccountRequirement.objects.create(account=acct, requirement='x')
            r.jtbds.set(js)
            r2 = AccountRequirement.objects.create(account=acct, requirement='y')  # a second ask counts the account once
            r2.jtbds.set(js[:1])

    def test_splits_clients_from_pipeline_and_counts_accounts_once(self):
        from .jtbd_views import jtbd_demand
        rows, top = jtbd_demand()
        by = {r['jtbd'].number: r for r in rows}
        self.assertEqual((by[1]['c'], by[1]['p'], by[1]['total']), (1, 1, 2))
        self.assertEqual((by[2]['c'], by[2]['p']), (1, 0))
        self.assertEqual(top, 2)
        self.assertEqual(rows[0]['jtbd'].number, 1)

    def test_page_renders_and_is_in_the_sidebar(self):
        r = self.client.get(reverse('pipeline:jtbd_priority'))
        self.assertContains(r, 'JTBD priority')
        self.assertContains(r, 'Paying Co')

    @override_settings(APP_MODE='usage', PIPELINE_URL='https://pipeline.example.test')
    def test_usage_mode_links_accounts_to_the_pipeline_app(self):
        # The usage deployment has no account_detail route, so account links must go through PIPELINE_URL.
        r = self.client.get(reverse('pipeline:jtbd_priority'))
        self.assertContains(r, 'https://pipeline.example.test/accounts/')

    @override_settings(APP_MODE='usage')
    def test_usage_sidebar_links_to_it(self):
        self.assertContains(self.client.get(reverse('pipeline:jtbd_priority')), reverse('pipeline:jtbd_priority'))


class DigestPilotJtbdTests(Base):
    """The pipeline digest lists open pilot questions; the usage digest lists open client JTBD work. Both link back to the account."""
    def setUp(self):
        super().setUp()
        from .models import AccountRequirement, FeatureJTBD
        self.j = FeatureJTBD.objects.get_or_create(number=1, defaults={'name': 'Find new leads'})[0]
        self.account.delete()
        self.open_pilot = Account.objects.create(name='Pilot Open Co', domain='po.com')
        self.finish_demo(self.open_pilot)
        self.no_demo = Account.objects.create(name='No Demo Co', domain='nd.com')
        self.client_acct = Account.objects.create(name='Client Co', domain='cc.com')
        StageProgress.objects.filter(account=self.client_acct).update(done=True)
        self.pipe_req = AccountRequirement.objects.create(account=self.open_pilot, requirement='Pipeline ask')
        self.pipe_req.jtbds.set([self.j])
        self.open_req = AccountRequirement.objects.create(account=self.client_acct, requirement='Open client ask')
        self.open_req.jtbds.set([self.j])
        self.done_req = AccountRequirement.objects.create(account=self.client_acct, requirement='Finished client ask', done=True)

    def test_pipeline_digest_lists_open_pilot_questions_with_answer_now(self):
        from pipeline import digest_email as de
        data = de.gather()
        self.assertEqual([a.name for a, _, _ in data['pilot']], ['Pilot Open Co'])  # not the account without a demo, not the client
        subject, html, text = de.render(data)
        self.assertIn('Pilot questions still open', html)
        self.assertIn('/accounts/%d/#t-pilot' % self.open_pilot.pk, html)
        self.assertIn('Answer now', html)
        self.assertNotIn('No Demo Co', html)
        self.assertIn('0 of 8 answered', html)

    def test_answered_pilot_leaves_the_digest(self):
        from pipeline import digest_email as de
        Account.objects.filter(pk=self.open_pilot.pk).update(
            pilot_point_a='a', pilot_point_b='b', pilot_metric='c', buying_first='d', expected_credits='e',
            annual_date=datetime.date(2027, 1, 1), annual_value='$1', buyer='who')
        self.assertEqual(de.gather()['pilot'], [])

    def test_usage_digest_shows_only_clients_open_jtbd_work_and_chart(self):
        from pipeline import usage_digest_email as ud
        j = ud.jtbd_section()
        self.assertEqual([a.name for a, _ in j['open']], ['Client Co'])
        self.assertEqual([r.requirement for r in j['open'][0][1]], ['Open client ask'])  # the completed one is not open
        self.assertEqual([(r['jtbd'].number, r['c']) for r in j['chart']], [(1, 1)])      # the pipeline account does not count
        html = ud._jtbd_html(j)
        self.assertIn('Mark complete', html)
        self.assertIn('/accounts/%d/#t-jtbd' % self.client_acct.pk, html)
        self.assertNotIn('Pipeline ask', html)
        self.assertNotIn('Pilot Open Co', html)

    def test_mark_complete_toggles_a_requirement(self):
        url = reverse('pipeline:requirement_toggle', args=[self.client_acct.pk, self.open_req.pk])
        self.assertEqual(self.client.post(url).status_code, 200)
        self.open_req.refresh_from_db()
        self.assertTrue(self.open_req.done)
        self.client.post(url)
        self.open_req.refresh_from_db()
        self.assertFalse(self.open_req.done)
        self.assertEqual(self.client.get(url).status_code, 405)

    def test_account_page_shows_the_mark_complete_button(self):
        self.finish_demo(self.client_acct)
        r = self.client.get(reverse('pipeline:account_detail', args=[self.client_acct.pk]))
        self.assertContains(r, 'Mark complete')
        self.assertContains(r, 'Done &middot; Reopen')


class PeopleTagTests(Base):
    """The daily AI tagging of people: who is picked, how the reply is read, and how the People table uses the tags."""
    GOOD = ('[{"name": "Ann Lee", "role": "Decision Maker", "reason": "CEO."}, {"name": "Bo Ray", "role": "champion", "reason": "VP BD."},'
            ' {"name": "Cy Dow", "role": "end user", "reason": "Manager."}, {"name": "Made Up", "role": "champion", "reason": "x"}]')

    def setUp(self):
        super().setUp()
        from .models import MappedPerson
        StageProgress.objects.filter(account=self.account, stage__in=[1, 2, 3]).update(done=True)
        self.assertGreater(Account.objects.get(pk=self.account.pk).score, 10)
        for i, (n, t) in enumerate([('Cy Dow', 'Marketing Manager'), ('Ann Lee', 'CEO'), ('Bo Ray', 'VP Business Development')]):
            MappedPerson.objects.create(domain='onesource.com', source_id=9000 + i, name=n, title=t)

    def test_parse_keeps_only_known_people_and_valid_roles(self):
        from .people_tags import parse
        got = parse('Here you go: ' + self.GOOD + ' done', ['Ann Lee', 'Bo Ray', 'Cy Dow'])
        self.assertEqual({k: v[0] for k, v in got.items()}, {'ann lee': 'decision_maker', 'bo ray': 'champion', 'cy dow': 'end_user'})
        self.assertIsNone(parse('no json here', ['Ann Lee']))
        self.assertIsNone(parse('[{"name": "Ann Lee", "role": "king"}]', ['Ann Lee']))

    def test_only_accounts_above_ten_without_tags_are_pending(self):
        from .models import PersonTag
        from .people_tags import pending
        low = Account.objects.create(name='Low', domain='low.com')
        self.assertEqual([a.name for a, _ in pending()], ['OneSource'])
        tag = PersonTag.objects.create(account=self.account, key='ann lee', name='Ann Lee', role='decision_maker')
        self.assertEqual([a.name for a, _ in pending()], ['OneSource'])  # tagged but not placed yet, and two people untagged
        for k, n in (('ann lee', 'Ann Lee'), ('bo ray', 'Bo Ray'), ('cy dow', 'Cy Dow')):
            PersonTag.objects.update_or_create(account=self.account, key=k, defaults={'name': n, 'role': 'end_user', 'placed': True, 'lane': 'bd'})
        self.assertEqual(pending(), [])
        from .models import MappedPerson
        MappedPerson.objects.create(domain='onesource.com', source_id=9500, name='Di New', title='Analyst')
        self.assertEqual([a.name for a, _ in pending()], ['OneSource'])  # a new person at a tagged account
        self.assertNotIn(low, [a for a, _ in pending()])

    def test_run_tags_sorts_the_people_table_and_emails(self):
        from unittest import mock
        from .models import PersonTag
        from .people_tags import run
        from .views import people_table
        with mock.patch('pipeline.people_tags.ask', return_value=(self.GOOD, 'OpenAI')), \
                mock.patch('pipeline.digest_email.send', return_value='id1') as send, \
                mock.patch.dict('os.environ', {'PEOPLE_TAG_EMAIL': 'to@example.com'}):
            result = run()
        self.assertEqual(result['tagged'], {'OneSource': 3})
        self.assertEqual(result['email'], 'sent')
        self.assertEqual(send.call_args[0][0], 'to@example.com')
        self.assertEqual(PersonTag.objects.filter(account=self.account).count(), 3)
        rows = people_table(self.account)
        self.assertEqual([r['name'] for r in rows], ['Ann Lee', 'Bo Ray', 'Cy Dow'])
        self.assertEqual([r['ai_label'] for r in rows], ['Decision maker', 'Champion', 'End user'])
        with mock.patch('pipeline.people_tags.ask') as ask:
            self.assertEqual(run()['tagged'], {})  # tagged accounts are not asked again
            ask.assert_not_called()

    HIER = ('[{"name": "Ann Lee", "role": "decision_maker", "reports_to": "", "reason": "CEO."},'
            ' {"name": "Bo Ray", "role": "champion", "reports_to": "Ann Lee", "reason": "VP BD."},'
            ' {"name": "Cy Dow", "role": "end_user", "reports_to": "Bo Ray", "reason": "Manager."}]')

    def test_hierarchy_is_stored_and_sent_to_the_chart(self):
        from unittest import mock
        from .models import PersonTag
        from .people_tags import run
        with mock.patch('pipeline.people_tags.ask', return_value=(self.HIER, 'OpenAI')), mock.patch.dict('os.environ', {'PEOPLE_TAG_EMAIL': ''}):
            run()
        self.assertEqual(dict(PersonTag.objects.values_list('key', 'reports_to')), {'ann lee': '', 'bo ray': 'ann lee', 'cy dow': 'bo ray'})
        self.assertEqual(dict(PersonTag.objects.values_list('key', 'lane')), {'ann lee': 'c_suite', 'bo ray': 'bd', 'cy dow': 'bd'})
        page = self.client.get(reverse('pipeline:account_detail', args=[self.account.pk]))
        self.assertContains(page, 'data-key="bo ray"')
        self.assertContains(page, 'data-boss="ann lee"')  # the line the chart draws from Ann to Bo
        self.assertContains(page, 'data-og-lines-svg')
        self.assertContains(page, 'data-og-edit')
        self.assertContains(page, 'og__cell--lead')

    def test_guard_enforces_the_seniority_rules(self):
        from .people_tags import guard
        self.assertEqual(guard('end_user', 'Senior Director of Business Development', False)[0], 'influencer')
        self.assertEqual(guard('end_user', 'Head of Project Management Office', False)[0], 'influencer')
        self.assertEqual(guard('end_user', 'Associate Director, Marketing', False), ('end_user', ''))
        self.assertEqual(guard('decision_maker', 'Chief Financial Officer', False)[0], 'influencer')
        self.assertEqual(guard('decision_maker', 'Chief Financial Officer', True), ('decision_maker', ''))
        self.assertEqual(guard('decision_maker', 'Chief Commercial Officer', False), ('decision_maker', ''))

    def test_context_carries_meetings_and_separates_tracker_from_map_roles(self):
        import json
        from .models import MeetingNote
        from .people_tags import context
        MeetingNote.objects.create(account=self.account, title='Call', who='Ann Lee led', landed='Liked it')
        got = json.loads(context(self.account, [{'name': 'A', 'title': 'CEO', 'role': 'Buyer', 'named': True}, {'name': 'B', 'title': 'VP', 'role': 'Decision maker', 'named': False}]))
        self.assertEqual(got['meetings'][0]['attendees'], 'Ann Lee led')
        self.assertEqual(got['people'][0]['role_in_tracker'], 'Buyer')
        self.assertEqual(got['people'][1]['role_in_company_map'], 'Decision maker')

    def test_no_more_than_two_champions_and_the_evidenced_one_stays(self):
        from unittest import mock
        from .models import MappedPerson, PersonTag
        from .people_tags import run
        self.account.champion = 'Zed Poe, Director Business Development'
        self.account.save()
        for i, (n, t) in enumerate([('Ann Lee', 'VP Sales Americas'), ('Bo Ray', 'Director of Sales'), ('Di Fox', 'Head of Sales Engineering Division')]):
            MappedPerson.objects.update_or_create(domain='onesource.com', source_id=9100 + i, defaults={'name': n, 'title': t})
        MappedPerson.objects.filter(name='Cy Dow').delete()
        MappedPerson.objects.filter(name='Bo Ray').update(title='Director of Sales')
        reply = ('[{"name": "Zed Poe", "role": "champion", "reports_to": "", "reason": "x"}, {"name": "Ann Lee", "role": "champion", "reports_to": "", "reason": "x"},'
                 ' {"name": "Bo Ray", "role": "champion", "reports_to": "", "reason": "x"}, {"name": "Di Fox", "role": "champion", "reports_to": "", "reason": "x"}]')
        with mock.patch('pipeline.people_tags.ask', return_value=(reply, 'OpenAI')), mock.patch.dict('os.environ', {'PEOPLE_TAG_EMAIL': ''}):
            run()
        roles = dict(PersonTag.objects.filter(account=self.account).values_list('name', 'role'))
        self.assertEqual(sum(1 for r in roles.values() if r == 'champion'), 2)
        self.assertEqual(roles.get('Zed Poe'), 'champion')

    def test_a_new_person_is_tagged_without_moving_the_others(self):
        from unittest import mock
        from .models import MappedPerson, PersonTag
        from .people_tags import run
        with mock.patch('pipeline.people_tags.ask', return_value=(self.HIER, 'OpenAI')), mock.patch.dict('os.environ', {'PEOPLE_TAG_EMAIL': ''}):
            run()
        PersonTag.objects.filter(account=self.account, key='bo ray').update(role='influencer')  # as if a person had moved it
        MappedPerson.objects.create(domain='onesource.com', source_id=9501, name='Di New', title='Marketing Analyst')
        reply = ('[{"name": "Ann Lee", "role": "end_user", "column": "other", "reports_to": "Cy Dow", "reason": "x"}, {"name": "Bo Ray", "role": "end_user", "column": "other", "reports_to": "", "reason": "x"},'
                 ' {"name": "Cy Dow", "role": "end_user", "column": "other", "reports_to": "", "reason": "x"}, {"name": "Di New", "role": "end_user", "column": "bd", "reports_to": "Bo Ray", "reason": "Analyst."}]')
        with mock.patch('pipeline.people_tags.ask', return_value=(reply, 'OpenAI')) as ask, mock.patch.dict('os.environ', {'PEOPLE_TAG_EMAIL': ''}):
            result = run()
        self.assertEqual(result['tagged'], {'OneSource': 1})
        self.assertIn('"role_fixed": "Decision maker"', ask.call_args[0][1])
        tags = {t.key: (t.role, t.reports_to, t.lane) for t in PersonTag.objects.filter(account=self.account)}
        self.assertEqual(tags['ann lee'], ('decision_maker', '', 'c_suite'))
        self.assertEqual(tags['bo ray'], ('influencer', 'ann lee', 'bd'))
        self.assertEqual(tags['di new'], ('end_user', 'bo ray', 'bd'))

    def test_editing_a_card_saves_a_manual_tag_that_the_ai_keeps(self):
        from unittest import mock
        from .models import PersonTag
        from .people_tags import run
        url = reverse('pipeline:person_tag', args=[self.account.pk])
        r = self.client.post(url, {'key': 'cy dow', 'role': 'champion', 'lane': 'sci', 'reports_to': 'ann lee'})
        self.assertEqual(r.json(), {'ok': True})
        tag = PersonTag.objects.get(account=self.account, key='cy dow')
        self.assertEqual((tag.role, tag.lane, tag.reports_to, tag.provider, tag.placed, tag.reason), ('champion', 'sci', 'ann lee', 'manual', True, 'Set by hand.'))
        self.assertEqual(self.client.post(url, {'key': 'ann lee', 'role': 'decision_maker', 'lane': 'c_suite', 'reports_to': 'cy dow'}).status_code, 400)  # a loop
        self.assertEqual(self.client.post(url, {'key': 'cy dow', 'role': 'king', 'lane': 'sci'}).status_code, 400)
        self.assertEqual(self.client.post(url, {'key': 'nobody', 'role': 'champion', 'lane': 'sci'}).status_code, 400)
        with mock.patch('pipeline.people_tags.ask', return_value=(self.HIER, 'OpenAI')), mock.patch.dict('os.environ', {'PEOPLE_TAG_EMAIL': ''}):
            run()
        tag.refresh_from_db()
        self.assertEqual((tag.role, tag.lane, tag.reports_to, tag.provider), ('champion', 'sci', 'ann lee', 'manual'))
        self.client.post(url, {'key': 'cy dow', 'action': 'reset'})
        self.assertFalse(PersonTag.objects.filter(account=self.account, key='cy dow').exists())

    def test_loops_are_cut_and_advisors_stay_outside(self):
        from .people_tags import clean_tree
        out = clean_tree({'a': 'b', 'b': 'a', 'c': 'a', 'd': 'a'}, {'a': 'decision_maker', 'b': 'champion', 'c': 'advisor', 'd': 'end_user'})
        self.assertEqual(out['c'], '')
        self.assertTrue(out['a'] == '' or out['b'] == '')
        self.assertEqual(out['d'], 'a')
        self.assertEqual(clean_tree({'x': 'c'}, {'x': 'end_user', 'c': 'advisor'}), {'x': ''})  # nobody reports to an advisor

    def test_roles_set_by_a_person_are_kept(self):
        from unittest import mock
        from .models import PersonTag
        from .people_tags import run
        PersonTag.objects.create(account=self.account, key='bo ray', name='Bo Ray', role='advisor', reason='Introduced us.', provider='manual')
        with mock.patch('pipeline.people_tags.ask', return_value=(self.HIER, 'OpenAI')) as ask, mock.patch.dict('os.environ', {'PEOPLE_TAG_EMAIL': ''}):
            run()
        self.assertIn('"role_fixed": "Advisor"', ask.call_args[0][1])
        bo = PersonTag.objects.get(account=self.account, key='bo ray')
        self.assertEqual((bo.role, bo.reason, bo.provider, bo.placed, bo.reports_to), ('advisor', 'Introduced us.', 'manual', True, ''))
        self.assertEqual(PersonTag.objects.get(account=self.account, key='cy dow').reports_to, '')  # the boss is an advisor, so Cy is a top

    def test_context_handles_numeric_tracker_fields(self):
        from .people_tags import context
        self.account.sales_marketing_team = 6
        self.account.save()
        self.assertIn('"sales_marketing_team": "6"', context(self.account, []))

    def test_failure_is_reported_and_stores_nothing(self):
        from unittest import mock
        from .models import PersonTag
        from .people_tags import run
        with mock.patch('pipeline.people_tags.ask', side_effect=RuntimeError('OpenAI answered 429; Groq answered 500')), \
                mock.patch('pipeline.digest_email.send', return_value='id1'), mock.patch.dict('os.environ', {'PEOPLE_TAG_EMAIL': 'to@example.com'}):
            result = run()
        self.assertEqual(result['tagged'], {})
        self.assertIn('OneSource', result['failed'])
        self.assertEqual(PersonTag.objects.count(), 0)

    def test_cron_needs_the_secret(self):
        from unittest import mock
        url = reverse('pipeline:people_tags_cron')
        with mock.patch.dict('os.environ', {'CRON_SECRET': 's3'}):
            self.assertEqual(self.client.get(url).status_code, 401)
            with mock.patch('pipeline.people_tags.run', return_value={'tagged': {}, 'failed': {}, 'left': 0, 'email': ''}):
                self.assertEqual(self.client.get(url, HTTP_AUTHORIZATION='Bearer s3').status_code, 200)
