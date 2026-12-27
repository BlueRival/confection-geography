"""Run: python3 -m unittest discover tools"""
import copy
import unittest

import check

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

    def test_a_city_in_no_region_and_an_id_used_twice_are_found(self):
        self.assertEqual(self.faults(lambda c: c['features'][1]['properties'].update(region='B')), ['Port: its region B is not in the file'])
        self.assertEqual(self.faults(lambda c: c['features'].append(c['features'][1])), ["the id ('city', 1) is there 2 times"])

    def test_a_file_without_notice_or_source_is_found(self):
        for key in ('notice', 'sources'):
            self.assertEqual(self.faults(lambda c, key=key: c.update({key: []})), ['the notices or the sources are missing'])


if __name__ == '__main__':
    unittest.main()
