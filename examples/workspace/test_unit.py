import unittest
from unittest.mock import MagicMock
from app import create_workspace


class Rules(unittest.TestCase):
    def test_store_trimmed_display_name(self):
        store = MagicMock()
        self.assertEqual(create_workspace({"name": " Blue "}, store), (201, {"name":"Blue"}))
        store.__setitem__.assert_called_once_with("blue", "Blue")

    def test_invalid_names_never_saved(self):
        for value in [None, {}, {"name":"  "}, {"name":7}]:
            with self.subTest(value=value):
                store = MagicMock()
                self.assertEqual(create_workspace(value, store)[0], 400)
                store.__setitem__.assert_not_called()

    def test_existing_record_never_overwritten(self):
        store = MagicMock()
        store.__contains__.return_value = True
        self.assertEqual(create_workspace({"name":"Blue"}, store)[0], 409)
        store.__setitem__.assert_not_called()
