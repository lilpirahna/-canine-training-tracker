import unittest
from tracker import Journal, wilson

class JournalTests(unittest.TestCase):
    def setUp(self):
        self.j = Journal(':memory:')
    def tearDown(self):
        self.j.close()
    def test_weighted_rate(self):
        self.j.record('Dog','Sit',10,10,5)
        self.j.record('dog','sit',30,0,5)
        self.assertEqual(self.j.report('DOG')[0]['success_rate'], .25)
    def test_invalid(self):
        for counts in [(0,0), (2,3), (2,-1)]:
            with self.assertRaises(ValueError): self.j.record('dog','sit',*counts,5)
    def test_isolation(self):
        self.j.record('dog','sit',10,9,5)
        self.assertEqual(self.j.report('other'),[])
    def test_uncertainty(self):
        self.assertLess(wilson(5,5)[0], wilson(100,100)[0])
    def test_recent(self):
        self.j.record('dog','sit',10,0,5)
        for _ in range(5): self.j.record('dog','sit',10,10,5)
        self.assertEqual(self.j.report('dog')[0]['recent_rate'],1)

if __name__ == '__main__': unittest.main()
