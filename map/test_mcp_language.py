"""Plain-language regression cases against the production MCP tool and workbook."""
from django.test import SimpleTestCase
from mcp_server.server import find_resources


class EverydayRequestTests(SimpleTestCase):
    def test_plain_language_returns_grounded_service(self):
        examples = {
            'medical.general': ["i don't have health care", "I don’t have healthcare",
                                'medical care', 'I need a checkup', 'Necesito atención médica'],
            'housing.emergency_shelter': ["I don't have a place to stay", 'Nowhere to sleep',
                                         'Sleeping in the car', 'No tengo donde dormir'],
            'housing.rent_eviction_help': ["I can't afford rent", 'My rent is overdue'],
            'food.pantry': ['The fridge is empty', 'Nothing left to eat', 'No tengo que comer'],
            'food.prepared_meals': ['Somewhere to eat', 'Comida caliente'],
            'utilities.bill_assistance': ['The power was disconnected', 'My water was cut off'],
            'employment.training_search': ['I got laid off', 'Out of work', 'Resume help'],
            'care.adult_day': ['Adult day care'],
            'care.hospice_palliative': ['Looking for palliative care'],
            'care.skilled_nursing': ['Nursing home'],
            'community.social_recreation': ['Senior activities'],
            'legal.criminal_defense': ['Public defender'],
            'legal.elder_estate': ['Estate planning'],
            'medical.rehabilitation': ['Physical therapy'],
            'disability.independent_living': ['Independent living skills'],
            'substance_use.detox': ['Medical detox'],
            'benefits.enrollment_navigation': ["I'm uninsured", 'My health insurance was cancelled',
                                               'Help getting health care coverage'],
            'essentials.clothing_supplies': ['Winter jacket', 'I need clean socks'],
            'childcare.early_learning': ['Looking for day care'],
            'digital.computers_internet': ['I need Wi-Fi', 'Need laptop access'],
            'mental_health.clinical': ['Coping with stress', 'Looking for therapy'],
            'financial.counseling': ['Budgeting help', 'Debt management'],
            'legal.assistance': ['I need an attorney'],
            'medical.dental': ['I have a broken molar', 'Necesito un dentista'],
            'family.youth_parenting': ['Parenting classes'],
            'navigation.case_management': ['Someone to help me navigate services'],
        }
        for service, phrases in examples.items():
            need = 'need:' + service
            for phrase in phrases:
                with self.subTest(phrase=phrase):
                    result = find_resources(phrase, location='21218')
                    self.assertEqual(result['route'], 'matches')
                    self.assertEqual(result['needs'], [need])
                    self.assertFalse(result['questions'])
                    for item in result['matches']:
                        self.assertIn(need, item['matched_needs'])
                        self.assertIn(item['reason'], item['resource']['description'])
                        self.assertIn('21218', item['distance_origin'])

    def test_distinguishes_context_constraints_and_declined_services(self):
        cases = [
            ("I don't need a doctor but I need a winter jacket", ['essentials.clothing_supplies']),
            ('I need a healthcare job', ['employment.training_search']),
            ('I need mental health care', ['mental_health.clinical']),
            ('Medical care and groceries', ['medical.general', 'food.pantry']),
            ('I need health coverage', ['benefits.enrollment_navigation']),
            ('No way to get to work', ['transportation.assistance']),
            ('Fare for the train', ['transportation.assistance']),
            ('I already have health care. I need groceries', ['food.pantry']),
            ('Civil legal aid', ['legal.civil_aid']),
            ('I need home health care', ['care.home']),
            ('I need a taxi', ['transportation.assistance']),
            ('Help preparing taxes', ['financial.tax_help']),
            ('My car needs a new muffler', []),
            ('I already found a doctor. Nowhere to stay', ['housing.emergency_shelter']),
        ]
        for phrase, expected in cases:
            with self.subTest(phrase=phrase):
                result = find_resources(phrase)
                self.assertCountEqual(result['needs'], ['need:'+n for n in expected])
        for query in ['I need a doctor without insurance', 'I need a doctor who takes Medicaid']:
            result = find_resources(query, location='21218')
            self.assertEqual([m['resource']['resource_id'] for m in result['matches']], [428])
            self.assertEqual(result['matches'][0]['eligibility'], 'supported_by_scoped_source_evidence')
        child_dental = find_resources('Need a dentist for my 8 year old. Medicaid.', location='21218')
        self.assertEqual([m['resource']['resource_id'] for m in child_dental['matches']], [1290])
        adult_dental = find_resources('I need a dentist who accepts Medicaid for an adult')
        self.assertNotIn(1290, [m['resource']['resource_id'] for m in adult_dental['matches']])
        result = find_resources('I need birth control')
        self.assertEqual(result['needs'], ['need:medical.sexual_reproductive'])
        for item in result['matches']:
            self.assertRegex(item['resource']['description'].lower(), 'birth control|family planning|contracept')
        for options in [
            {'need_text': 'I need a disaster relief grant'},
            {'need_text': 'medical care', 'location': 'Tokyo'},
            {'need_text': 'groceries without ID'},
            {'need_text': 'I need a doctor', 'constraints': [
                {'kind': 'insurance', 'value': 'unconfirmed plan', 'hard': True}]},
        ]:
            with self.subTest(options=options):
                self.assertEqual(find_resources(**options)['route'], 'no_match')
