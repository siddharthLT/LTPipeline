import datetime
from unittest import mock

from django.contrib.auth import authenticate
from django.test import TestCase, override_settings
from django.utils import timezone

from accounts import otp
from accounts.models import LoginCode, User
from pipeline.models import Account
from sharepoint import questions
from sharepoint.models import TeamPortal, TeamSetupResponse

PAGE = '/stevanato-lunartree-setup'


@override_settings(APP_MODE='sharepoint', ROOT_URLCONF='sharepoint.root', LOGIN_URL='sharepoint:login', LOGIN_REDIRECT_URL=PAGE)
class SharepointTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user('customer@example.com', None, portal='stevanato')
        self.team = User.objects.create_user('Team@lunartree.bio', 'pw-12345-xyz', is_staff=True)
        patch = mock.patch('accounts.otp._deliver')
        self.sent = patch.start()
        self.addCleanup(patch.stop)

    def code(self):
        return self.sent.call_args[0][1]

    def ask(self, email='customer@example.com'):
        return self.client.post('/login/', {'email': email})

    def sign_in(self, email='customer@example.com'):
        self.ask(email)
        return self.client.post('/login/code/', {'code': self.code()})

    def test_stevanato_user_signs_in_and_lands_on_the_page(self):
        r = self.ask()
        self.assertRedirects(r, '/login/code/')
        self.assertEqual(len(self.code()), 6)
        self.assertTrue(self.code().isdigit())
        r = self.client.post('/login/code/', {'code': self.code()})
        self.assertRedirects(r, PAGE, fetch_redirect_response=False)
        page = self.client.get(PAGE)
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, 'customer@example.com')
        self.assertIn('noindex', page['X-Robots-Tag'])
        self.assertIn('no-store', page['Cache-Control'])
        self.assertEqual(self.client.get(PAGE + '/').status_code, 200)

    def test_team_member_uses_the_same_code_flow_and_email_is_case_insensitive(self):
        self.assertRedirects(self.sign_in('  TEAM@lunartree.bio '), '/', fetch_redirect_response=False)
        self.assertEqual(self.client.get(PAGE).status_code, 200)

    def test_any_other_email_is_denied_and_nothing_is_sent(self):
        r = self.ask('someone@gmail.com')
        self.assertEqual(r.status_code, 403)
        self.assertContains(r, 'Access denied', status_code=403)
        self.sent.assert_not_called()
        self.assertEqual(LoginCode.objects.count(), 0)

    def test_inactive_user_is_denied(self):
        self.customer.is_active = False
        self.customer.save()
        self.assertEqual(self.ask().status_code, 403)

    def test_the_page_needs_a_sign_in(self):
        r = self.client.get(PAGE)
        self.assertRedirects(r, '/login/?next=' + PAGE, fetch_redirect_response=False)

    def test_code_page_without_asking_for_a_code_goes_back_to_login(self):
        self.assertRedirects(self.client.get('/login/code/'), '/login/')

    def test_wrong_code_fails_and_five_wrong_tries_burn_the_code(self):
        self.ask()
        good = self.code()
        bad = '000000' if good != '000000' else '111111'
        for _ in range(5):
            self.assertEqual(self.client.post('/login/code/', {'code': bad}).status_code, 400)
        self.assertEqual(self.client.post('/login/code/', {'code': good}).status_code, 400)
        self.assertEqual(self.client.get(PAGE).status_code, 302)

    def test_code_expires_after_ten_minutes(self):
        self.ask()
        LoginCode.objects.update(created_at=timezone.now() - datetime.timedelta(minutes=11))
        self.assertEqual(self.client.post('/login/code/', {'code': self.code()}).status_code, 400)

    def test_a_code_works_once(self):
        self.sign_in()
        code = self.code()
        self.client.post('/logout/')
        self.client.cookies.pop('sessionid', None)
        session = self.client.session  # a fresh session that has asked for a code for this address
        session['otp_email'] = self.customer.email
        session.save()
        self.assertTrue(LoginCode.objects.filter(email=self.customer.email, used=True).exists())
        r = self.client.post('/login/code/', {'code': code})
        self.assertEqual(r.status_code, 400, r.headers)

    def test_a_new_code_replaces_the_old_one(self):
        self.ask()
        old = self.code()
        LoginCode.objects.update(created_at=timezone.now() - datetime.timedelta(minutes=1))
        self.client.post('/login/resend/')
        new = self.code()
        self.assertNotEqual(old, new)
        self.assertEqual(self.client.post('/login/code/', {'code': old}).status_code, 400)
        self.assertRedirects(self.client.post('/login/code/', {'code': new}), PAGE, fetch_redirect_response=False)

    def test_asking_again_straight_away_is_refused(self):
        self.ask()
        self.client.post('/login/resend/')
        self.assertEqual(self.sent.call_count, 1)

    def test_at_most_five_codes_per_fifteen_minutes(self):
        for _ in range(5):
            self.assertIsNone(otp.request_code(self.customer.email))
            LoginCode.objects.update(created_at=timezone.now() - datetime.timedelta(minutes=2))
        self.assertEqual(otp.request_code(self.customer.email), otp.TOO_MANY)

    def test_a_failed_send_leaves_no_usable_code(self):
        self.sent.side_effect = RuntimeError('resend down')
        r = self.ask()
        self.assertContains(r, 'could not send')
        self.assertEqual(LoginCode.objects.count(), 0)

    def test_a_stevanato_login_cannot_open_another_portal_or_anything_else(self):
        self.sign_in()
        self.customer.portal = 'someone-else'
        self.customer.save()
        self.assertEqual(self.client.get(PAGE).status_code, 403)
        for url in ('/admin/', '/usage/', '/actions/', '/accounts/1/'):
            self.assertEqual(self.client.get(url).status_code, 404, url)

    def save(self, answers):
        return self.client.post(PAGE + '/save', {'answers': answers}, content_type='application/json')

    def test_answers_save_per_field_and_show_again(self):
        self.sign_in()
        self.assertEqual(self.save({'org_types': ['cro', 'other'], 'org_types_other': 'Pipeline depth'}).status_code, 200)
        self.assertEqual(self.save({'high_opportunity': 'Phase III injectables', 'additional_inputs': 'None'}).status_code, 200)
        row = TeamSetupResponse.objects.get()
        self.assertEqual(row.org_types, ['cro', 'other'])  # the second save left it alone
        self.assertEqual((row.org_types_other, row.high_opportunity, row.updated_by), ('Pipeline depth', 'Phase III injectables', self.customer.email))
        page = self.client.get(PAGE)
        self.assertContains(page, 'value="cro" checked')
        self.assertContains(page, 'value="Pipeline depth"')

    def test_bad_answers_are_rejected_and_nothing_is_stored(self):
        self.sign_in()
        for bad in ({'portal': 'x'}, {'org_types': ['nope']}, {'high_opportunity': ['x']}, {'fit_method': 'combined'}, {'additional_inputs_other': 'x'},
                    {'high_opportunity': 'x', 'updated_by': 'a@b.co'}, {}):
            self.assertEqual(self.save(bad).status_code, 400, bad)
        self.assertFalse(TeamSetupResponse.objects.exists())

    def test_saving_needs_a_sign_in_for_this_portal(self):
        self.assertEqual(self.save({'high_opportunity': 'x'}).status_code, 302)
        self.sign_in()
        self.customer.portal = 'someone-else'
        self.customer.save()
        self.assertEqual(self.save({'high_opportunity': 'x'}).status_code, 403)
        self.assertFalse(TeamSetupResponse.objects.exists())

    def test_second_tab_asks_what_kind_of_companies_fit_you(self):
        second = questions.SECTIONS[1]
        self.assertEqual((second['key'], second['tab']), ('targeting', 'What kind of companies fit you?'))
        self.assertEqual([(q['number'], q['field']) for q in second['questions']], [(4, 'org_types'), (5, 'clinical_stages'), (6, 'modalities'), (7, 'therapeutic_areas'), (8, 'funding_stages')])
        self.assertEqual([len(q['options']) for q in second['questions']], [15, 9, 18, 13, 8])  # each ends in "Other (please specify)"
        self.sign_in()
        self.assertEqual(self.save({'org_types': ['cdmo_cmo', 'other'], 'org_types_other': 'Packaging distributors',
                                    'clinical_stages': ['phase_i', 'phase_ii'], 'modalities': ['biologics', 'glp1_peptides'],
                                    'therapeutic_areas': ['oncology', 'womens_health'], 'funding_stages': ['series_a', 'grant_funded']}).status_code, 200)
        row = TeamSetupResponse.objects.get()
        self.assertEqual((row.org_types, row.org_types_other, row.clinical_stages, row.modalities),
                         (['cdmo_cmo', 'other'], 'Packaging distributors', ['phase_i', 'phase_ii'], ['biologics', 'glp1_peptides']))
        page = self.client.get(PAGE)
        self.assertContains(page, 'What kind of organisations do you sell to?')
        self.assertContains(page, 'value="phase_i" checked')
        self.assertContains(page, 'value="Packaging distributors"')
        self.assertEqual((row.therapeutic_areas, row.funding_stages), (['oncology', 'womens_health'], ['series_a', 'grant_funded']))
        for bad in ({'modalities': ['nope']}, {'modalities': ['small_molecules']}, {'filters': ['x']}, {'divisions': ['x']}):
            self.assertEqual(self.save(bad).status_code, 400, bad)

    def test_every_question_has_its_columns(self):
        names = {f.name for f in TeamSetupResponse._meta.get_fields()}
        for field, q in questions.QUESTIONS.items():
            self.assertIn(field, names)
            if q['kind'] in (questions.CHECK, questions.RADIO):
                self.assertIn(field + '_other', names)

    def test_the_first_tab_is_understanding_your_business_with_three_text_questions(self):
        first = questions.SECTIONS[0]
        self.assertEqual((first['key'], first['tab']), ('business', 'Understanding your Business'))
        self.assertEqual([(q['number'], q['field'], q['kind']) for q in first['questions']],
                         [(1, 'business_overview', questions.TEXT), (2, 'services_revenue', questions.TEXT), (3, 'differentiators', questions.TEXT)])
        self.assertEqual([q['number'] for s in questions.SECTIONS for q in s['questions']], list(range(1, 32)))  # 1 to 18 for BD, then 19 to 31 for R&D
        self.sign_in()
        page = self.client.get(PAGE)
        self.assertContains(page, 'Understanding your Business')
        self.assertContains(page, 'What does Stevanato do?')
        self.assertContains(page, 'What are the services you provide and your revenue model?')
        self.assertContains(page, 'What sets you apart from your competitors?')
        self.assertNotContains(page, '{company}')

    def test_the_page_says_who_the_setup_is_for_with_a_logo_and_a_dropdown_of_just_that_company(self):
        self.sign_in()
        page = self.client.get(PAGE)
        self.assertContains(page, 'Team Setup for:')
        self.assertContains(page, 'img/portals/stevanato.jpg')
        html = page.content.decode()
        select = html[html.index('<select'):html.index('</select>')]
        self.assertEqual(select.count('<option'), 1)
        self.assertIn('Stevanato', select)

    def test_business_answers_hold_at_least_500_characters_and_stop_at_1000(self):
        self.sign_in()
        long = 'x' * 600
        self.assertEqual(self.save({'business_overview': long, 'services_revenue': 'Vials and syringes', 'differentiators': 'y' * 1500}).status_code, 200)
        row = TeamSetupResponse.objects.get()
        self.assertEqual(row.business_overview, long)
        self.assertEqual(row.services_revenue, 'Vials and syringes')
        self.assertEqual(len(row.differentiators), questions.MAX_ANSWER)
        page = self.client.get(PAGE)
        self.assertContains(page, 'maxlength="1000"', count=7)
        self.assertContains(page, long)
        self.assertEqual(self.save({'business_overview': ['not text']}).status_code, 400)
        self.assertEqual(self.save({'business_overview_other': 'x'}).status_code, 400)  # text questions have no "other"

    def test_third_tab_asks_how_to_score_opportunities(self):
        third = questions.SECTIONS[2]
        self.assertEqual((third['tab'], third['title']), ('Scoring', 'How should BioLens score opportunities for you?'))
        self.assertEqual([(q['field'], q['kind']) for q in third['questions']],
                         [(f, questions.TEXT) for f in ('high_opportunity', 'medium_opportunity', 'low_opportunity')])
        self.sign_in()
        page = self.client.get(PAGE)
        self.assertContains(page, 'MEDIUM-fit opportunity for Stevanato?')
        self.assertContains(page, 'The accounts your reps should act on now.')

    def test_fourth_tab_takes_regions_and_who_covers_them(self):
        fourth = questions.SECTIONS[3]
        self.assertEqual((fourth['tab'], [q['field'] for q in fourth['questions']]),
                         ('Your Teams and Regions', ['geographies', 'territories', 'bd_team']))
        self.sign_in()
        ana = {'name': 'Ana', 'email': 'ana@example.com', 'territory': 'DACH', 'digest': True}
        blank = {'name': '', 'email': '', 'territory': '', 'digest': False}
        self.assertEqual(self.save({'geographies': ['europe'], 'bd_team': [ana, blank]}).status_code, 200)
        self.assertEqual(TeamSetupResponse.objects.get().bd_team, [ana])
        self.assertContains(self.client.get(PAGE), 'value="DACH"')
        for bad in ({'bd_team': 'Ana'}, {'bd_team': ['Ana']}, {'bd_team': [{'role': 'x'}]}, {'bd_team': [{'name': 1}]}, {'bd_team': [dict(ana, digest='yes')]},
                    {'bd_team': [ana] * 101}, {'bd_team_other': 'x'}):
            self.assertEqual(self.save(bad).status_code, 400, bad)
        self.assertEqual(self.save({'bd_team': [blank]}).status_code, 200)  # everyone deleted
        self.assertEqual(TeamSetupResponse.objects.get().bd_team, [])

    def test_fifth_tab_is_account_research(self):
        fifth = questions.SECTIONS[4]
        self.assertEqual((fifth['tab'], [q['field'] for q in fifth['questions']]), ('Account research', ['stakeholders', 'drug_programs']))
        self.sign_in()
        self.assertEqual(self.save({'stakeholders': ['quality_regulatory'], 'drug_programs': ['ophthalmic']}).status_code, 200)
        self.assertContains(self.client.get(PAGE), 'value="ophthalmic" checked')
        self.assertEqual(self.save({'priority_stakeholders': ['rnd']}).status_code, 400)

    def test_watchlist_is_an_optional_text_box(self):
        q = questions.QUESTIONS['watchlist']
        self.assertEqual((q['kind'], q['optional']), (questions.TEXT, True))
        self.sign_in()
        self.assertEqual(self.save({'watchlist': 'RTU vials, Acme Bio'}).status_code, 200)
        self.assertContains(self.client.get(PAGE), 'RTU vials, Acme Bio')

    def test_each_tab_has_one_visual_and_the_last_question_is_optional(self):
        self.assertTrue(questions.QUESTIONS['additional_inputs']['optional'])
        self.sign_in()
        page = self.client.get(PAGE)
        for section in questions.SECTIONS:
            self.assertContains(page, 'data-visual="%s"' % section['key'], count=1)

    def test_logout(self):
        self.sign_in()
        self.client.post('/logout/')
        self.assertEqual(self.client.get(PAGE).status_code, 302)

    def test_next_is_only_followed_on_this_site(self):
        self.client.get('/login/?next=https://evil.example/')
        self.assertRedirects(self.sign_in(), PAGE, fetch_redirect_response=False)


class CustomerLoginsStayOutOfTheTeamApps(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user('customer@example.com', 'pw-12345-xyz', portal='stevanato')

    def test_a_customer_cannot_sign_in_with_a_password(self):
        self.assertIsNone(authenticate(username='customer@example.com', password='pw-12345-xyz'))
        r = self.client.post('/accounts/login/', {'username': self.customer.email, 'password': 'pw-12345-xyz'})
        self.assertFalse(r.wsgi_request.user.is_authenticated)

    @override_settings(APP_MODE='all')
    def test_a_code_session_is_worthless_outside_the_sharepoint_deployment(self):
        from django.contrib.auth import login
        from django.test import RequestFactory
        from django.contrib.sessions.backends.db import SessionStore
        req = RequestFactory().get('/')
        req.session = SessionStore()
        login(req, self.customer, backend=otp.BACKEND)
        req.session.save()
        self.client.cookies['sessionid'] = req.session.session_key
        self.assertEqual(self.client.get('/').status_code, 302)  # sent to the login page, not the dashboard

    def test_a_team_member_still_signs_in_with_a_password(self):
        User.objects.create_user('a@b.co', 'pw-12345-xyz')
        self.assertIsNotNone(authenticate(username='a@b.co', password='pw-12345-xyz'))


class ModeTests(TestCase):
    def test_sharepoint_is_a_valid_mode_and_other_values_are_not(self):
        import subprocess
        import sys
        import os
        env = dict(os.environ, APP_MODE='sharepoint', DATABASE_URL='')
        out = subprocess.run([sys.executable, 'manage.py', 'check'], env=env, capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        env['APP_MODE'] = 'nonsense'
        self.assertNotEqual(subprocess.run([sys.executable, 'manage.py', 'check'], env=env, capture_output=True, text=True).returncode, 0)


@override_settings(APP_MODE='sharepoint', ROOT_URLCONF='sharepoint.root', LOGIN_URL='sharepoint:login', LOGIN_REDIRECT_URL=PAGE)
class MabionTests(TestCase):
    URL = '/mabion-lunartree-setup'

    def test_mabion_has_its_own_page_and_answers(self):
        TeamSetupResponse.objects.create(portal='stevanato', business_overview='Glass containment')
        self.client.force_login(User.objects.create_user('someone@mabion.eu', None, portal='mabion'), backend='accounts.backends.OTPBackend')
        page = self.client.get(self.URL)
        self.assertContains(page, 'What does Mabion do?')
        for other in ('Stevanato', 'Glass containment', 'Simone', 'Fabio', 'vials'):
            self.assertNotContains(page, other)
        saved = self.client.post(self.URL + '/save', {'answers': {'business_overview': 'Biologics CDMO'}}, content_type='application/json')
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(TeamSetupResponse.objects.get(portal='mabion').business_overview, 'Biologics CDMO')
        self.assertEqual(TeamSetupResponse.objects.get(portal='stevanato').business_overview, 'Glass containment')
        self.assertEqual(self.client.get(PAGE).status_code, 403)
        self.assertRedirects(self.client.get('/'), self.URL)


@override_settings(APP_MODE='sharepoint', ROOT_URLCONF='sharepoint.root', LOGIN_URL='sharepoint:login', LOGIN_REDIRECT_URL=PAGE)
class CopilotTests(TestCase):
    URL = '/sharepoint-stevanato-copilot'

    def setUp(self):
        self.customer = User.objects.create_user('customer@example.com', None, portal='stevanato')

    def open(self):
        self.client.force_login(self.customer, backend='accounts.backends.OTPBackend')
        return self.client.get(self.URL)

    def test_sign_in_is_required(self):
        r = self.client.get(self.URL)
        self.assertEqual(r.status_code, 302)
        self.assertIn('/login/', r['Location'])

    def test_shows_every_question_and_the_answers_already_saved(self):
        TeamSetupResponse.objects.create(portal='stevanato', business_overview='Glass containment', geographies=['europe'])
        r = self.open()
        self.assertIn('noindex', r['X-Robots-Tag'])
        for field in [f for f in questions.QUESTIONS if not f.startswith('rd_')]:  # the copilot covers the BD setup only
            self.assertContains(r, 'data-question="%s"' % field)
        self.assertContains(r, 'Glass containment')
        self.assertContains(r, 'value="europe" data-label="Europe" checked')

    def test_the_form_does_not_link_to_it(self):
        self.client.force_login(self.customer, backend='accounts.backends.OTPBackend')
        self.assertNotContains(self.client.get(PAGE), 'copilot')


@override_settings(APP_MODE='sharepoint', ROOT_URLCONF='sharepoint.root', LOGIN_URL='sharepoint:login', LOGIN_REDIRECT_URL='/')
class PortalChooserTests(TestCase):
    def sign_in_as(self, user):
        self.client.force_login(user, backend='accounts.backends.OTPBackend')

    def test_the_team_chooses_and_a_customer_goes_to_their_own_form(self):
        self.sign_in_as(User.objects.create_user('team@lunartree.bio', None))
        page = self.client.get('/')
        self.assertContains(page, 'Which team setup do you want to see?')
        self.assertContains(page, '/stevanato-lunartree-setup')
        self.assertContains(page, '/mabion-lunartree-setup')
        self.assertEqual(self.client.get('/nobody-lunartree-setup').status_code, 404)

    def test_switching_bd_off_closes_the_form(self):
        TeamPortal.objects.filter(slug='mabion').update(bd_enabled=False)
        self.sign_in_as(User.objects.create_user('someone@mabion.eu', None, portal='mabion'))
        self.assertEqual(self.client.get('/mabion-lunartree-setup').status_code, 403)
        r = self.client.post('/mabion-lunartree-setup/save', {'answers': {'business_overview': 'x'}}, content_type='application/json')
        self.assertEqual(r.status_code, 403)


class GenerateTeamSetupTests(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_user('team@lunartree.bio', 'pw-12345-xyz'), backend='accounts.backends.PasswordBackend')

    def test_generate_add_and_remove_a_user(self):
        account = Account.objects.create(name='Acme Bio', domain='acmebio.com')
        self.client.post('/team-setups/new/', {'account': account.pk})
        team = TeamPortal.objects.get(slug='acme-bio')
        self.assertTrue(team.bd_enabled)
        self.assertContains(self.client.get('/team-setups/'), 'https://sharepoint.lunartreedata.live/acme-bio-lunartree-setup')
        self.client.post('/team-setups/acme-bio/users/', {'name': 'Jo', 'email': 'Jo@acmebio.com'})
        user = User.objects.get(email='jo@acmebio.com')
        self.assertEqual((user.portal, user.is_active, user.has_usable_password()), ('acme-bio', True, False))
        self.client.post('/team-setups/acme-bio/users/%d/remove/' % user.pk)
        user.refresh_from_db()
        self.assertFalse(user.is_active)

    def test_lunartree_addresses_are_not_made_customers_and_rd_can_be_switched_on(self):
        self.client.post('/team-setups/mabion/users/', {'email': 'team@lunartree.bio'})
        self.assertEqual(User.objects.get(email='team@lunartree.bio').portal, '')
        self.client.post('/team-setups/mabion/toggle/rd/', {'on': '1'})
        self.assertTrue(TeamPortal.objects.get(slug='mabion').rd_enabled)


@override_settings(APP_MODE='sharepoint', ROOT_URLCONF='sharepoint.root', LOGIN_URL='sharepoint:login', LOGIN_REDIRECT_URL='/')
class RdSetupTests(TestCase):
    URL = '/mabion-lunartree-setup'

    def setUp(self):
        self.client.force_login(User.objects.create_user('someone@mabion.eu', None, portal='mabion'), backend='accounts.backends.OTPBackend')

    def save(self, answers):
        return self.client.post(self.URL + '/save', {'answers': answers}, content_type='application/json')

    def test_rd_tabs_and_answers_only_when_rd_is_on(self):
        self.assertNotContains(self.client.get(self.URL), 'R&amp;D capabilities')
        self.assertEqual(self.save({'rd_platform': 'x'}).status_code, 400)
        TeamPortal.objects.filter(slug='mabion').update(rd_enabled=True)
        page = self.client.get(self.URL)
        for text in ('R&amp;D capabilities', 'Molecule profile', 'Scope check', 'Sponsor viability', 'Which teams should get actions?'):
            self.assertContains(page, text)
        self.assertEqual(self.save({'rd_high': [{'name': 'Technical fit', 'text': 'Routine'}], 'rd_low': [], 'rd_profile_fields': ['sponsor']}).status_code, 200)
        row = TeamSetupResponse.objects.get(portal='mabion')
        self.assertEqual((row.rd_high, row.rd_low, row.rd_medium), ([{'name': 'Technical fit', 'text': 'Routine'}], [], None))
        self.assertEqual(self.save({'rd_high': [{'weight': '1'}]}).status_code, 400)
