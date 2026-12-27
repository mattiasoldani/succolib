import unittest
from inspect import signature

import succolib as sl


class DefaultArgumentTests(unittest.TestCase):
    def test_datasets_do_not_share_configuration(self):
        first = sl.cAkDataset("ROOT", "runXXXXXX.root", ["1"])
        first.varlist.append("x")
        first.treeMap["x"] = "raw_x"
        first.asciiMap.append("x")
        first.descFrac["1"] = 0.5
        first.mirrorMap["1"] = ["x"]

        second = sl.cAkDataset("ROOT", "runXXXXXX.root", ["1"])
        self.assertEqual(second.varlist, [])
        self.assertEqual(second.treeMap, {})
        self.assertEqual(second.asciiMap, [])
        self.assertEqual(second.descFrac, {})
        self.assertEqual(second.mirrorMap, {})

    def test_explicit_dataset_options_are_preserved(self):
        fractions = {}
        columns = []
        dataset = sl.cAkDataset(
            "ASCII", "runXXXXXX.dat", ["1"], asciiMap=columns, descFrac=fractions
        )
        self.assertIs(dataset.asciiMap, columns)
        self.assertIs(dataset.descFrac, fractions)

        # Passing None explicitly asks uproot for all branches.
        dataset = sl.cAkDataset("ROOT", "runXXXXXX.root", ["1"], varlist=None)
        self.assertIsNone(dataset.varlist)

    def test_tracks_do_not_share_projections(self):
        first = sl.cTrack((0, 1), (0, 2), (0, 1))
        first.dictProjections["Screen"] = 3
        first.full_analysis()
        self.assertEqual(first.xScreen, 3)

        second = sl.cTrack((0, 1), (0, 2), (0, 1))
        second.full_analysis()
        self.assertEqual(second.dictProjections, {})
        self.assertFalse(hasattr(second, "xScreen"))

    def test_no_mutable_defaults(self):
        for func in (sl.asciiToDfMulti, sl.asciiToAkMulti, sl.npzToDfMulti,
                     sl.rootToDfMulti, sl.rootToAkMulti, sl.cAkDataset, sl.cTrack):
            for param in signature(func).parameters.values():
                with self.subTest(function=func.__name__, argument=param.name):
                    self.assertNotIsInstance(param.default, (dict, list, set))
