import unittest
from core.comparator import Comparator

class TestComparator(unittest.TestCase):
    def test_hybrid_method_crash(self):
        """Test that using 'hybrid' method does not crash."""
        comparator = Comparator()
        # This triggers the bug if 'hybrid' is not in stats
        try:
            comparator.update('hybrid', True, True, False)
        except KeyError:
            self.fail("Comparator.update raised KeyError for 'hybrid' method")

    def test_dynamic_method_names(self):
        """Test that arbitrary method names work."""
        comparator = Comparator()
        comparator.update('new_method', True, True, True)
        self.assertIn('new_method', comparator.stats)
        self.assertEqual(comparator.stats['new_method']['triggers'], 1)

    def test_partial_initialization_recovery(self):
        """Test that the comparator recovers from partially initialized stats."""
        comparator = Comparator()
        # Manually create a partial entry
        comparator.stats['partial'] = {'interactions': 5}

        # This should not crash and should fill in missing keys
        comparator.update('partial', True, False, False)

        self.assertEqual(comparator.stats['partial']['interactions'], 5)
        self.assertEqual(comparator.stats['partial']['overlap_frames'], 1)
        self.assertIn('annotations', comparator.stats['partial'])
        self.assertIn('triggers', comparator.stats['partial'])

if __name__ == '__main__':
    unittest.main()
