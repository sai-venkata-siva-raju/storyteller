"""Offline Ramayanam staging and render checks. Never invoke a publisher."""
import unittest

import daily
import cinema
import staging
from direction import SHARED
from performers import STAGE_CAST


class RamayanamStaging(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.book = daily.episodes()

    def story(self, number):
        beats = daily.parse(self.book[number])[1]
        return beats, staging.plan(beats, number, series='ramayana')

    def test_all_episodes_use_shared_ramayana_staging(self):
        self.assertEqual(list(self.book), list(range(1, 101)))
        for number in self.book:
            beats, shots = self.story(number)
            self.assertEqual(len(shots), len(beats))
            for shot in shots:
                self.assertIn(shot.realm, cinema.ATLAS)
                self.assertIn(shot.action, SHARED)
                self.assertFalse(shot.arc)
                self.assertTrue(all(name in STAGE_CAST for name in shot.people))

    def test_render_formats(self):
        for number in (1, 7, 50, 100):
            beats, shots = self.story(number)
            for wide, size in ((False, (720, 1280)), (True, (1280, 720))):
                image = cinema.render(shots[0], beats[0], .6, 2.4, .7, wide)
                self.assertEqual(image.size, size)
