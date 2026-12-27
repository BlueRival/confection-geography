"""Run: python3 -m unittest discover tools"""
import copy
import unittest

import check
import insets

GOOD = {
    'notice': ['For reference only.', 'No warranty.'],
    'sources': ['A source'],
    'features': [
        {'properties': {'type': 'region', 'id': 'A', 'name': 'Alpha'},
         'geometry': {'coordinates': [[[[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]]]}},
        {'properties': {'type': 'city', 'id': 1, 'name': 'Port', 'region': 'A'}, 'geometry': {'coordinates': [0.5, 0.5]}},
    ],
}


class Check(unittest.TestCase):
    def faults(self, change) -> list[str]:
        content = copy.deepcopy(GOOD)
        change(content)
        return check.faults_of(content)

    def test_a_good_file_has_no_fault(self):
        self.assertEqual(check.faults_of(GOOD), [])

    def test_a_broken_outline_is_found(self):
        def ring(content):
            return content['features'][0]['geometry']['coordinates'][0][0]
        self.assertEqual(self.faults(lambda c: ring(c).pop()), ['A: a ring is not closed'])
        self.assertEqual(self.faults(lambda c: ring(c).reverse()), ['A: a ring runs the wrong way'])
        self.assertIn('A: a point is not on the globe', self.faults(lambda c: ring(c).__setitem__(1, [200, 0])))
        self.assertEqual(self.faults(lambda c: c['features'][0]['geometry']['coordinates'].clear()), ['A: the outline is empty'])

    def test_a_box_that_is_empty_or_cuts_an_outline_is_found(self):
        self.assertEqual(self.faults(lambda c: c.update(insets=[[-1, -1, 2, 2]])), [])
        self.assertEqual(self.faults(lambda c: c.update(insets=[[5, 5, 6, 6]])), ['the box [5, 5, 6, 6] is empty'])
        self.assertEqual(self.faults(lambda c: c.update(insets=[[-1, -1, 0.5, 2]])), ['the box [-1, -1, 0.5, 2] cuts an outline in two'])

    def test_a_box_can_cross_the_date_line(self):
        self.assertEqual([insets.is_in([170, 0, -170, 9], place) for place in ((175, 1), (-175, 1), (0, 1), (175, 10))], [True, True, False, False])

    def test_a_city_in_no_region_and_an_id_used_twice_are_found(self):
        self.assertEqual(self.faults(lambda c: c['features'][1]['properties'].update(region='B')), ['Port: its region B is not in the file'])
        self.assertEqual(self.faults(lambda c: c['features'].append(c['features'][1])), ["the id ('city', 1) is there 2 times"])

    def test_a_file_without_notice_or_source_is_found(self):
        for key in ('notice', 'sources'):
            self.assertEqual(self.faults(lambda c, key=key: c.update({key: []})), ['the notices or the sources are missing'])


if __name__ == '__main__':
    unittest.main()
