"""Offline staging checks for the active Ramayanam edition."""
import unittest
from hashlib import blake2b
from unittest.mock import patch

import daily
import cinema
import direction
import staging


class MotionTests(unittest.TestCase):
    def test_legacy_direction_sheets_remain_well_formed(self):
        styles = {}
        for arc, numbers in direction.ARCS.items():
            module, rows = direction.sheet(arc)
            self.assertEqual(set(rows), set(numbers) - direction.SPECIAL)
            for name, spec in module.EXTRA.items():
                self.assertEqual(styles.setdefault(name, spec), spec, name)

    def test_ramayana_uses_generic_cues_for_all_episodes(self):
        book = daily.episodes()
        self.assertEqual(list(book), list(range(1, 101)))
        for number, story in book.items():
            beats = daily.parse(story)[1]
            shots = staging.plan(beats, number, series='ramayana')
            self.assertEqual(len(shots), len(beats))
            for beat, shot in zip(beats, shots, strict=True):
                self.assertIn(shot.action, direction.SHARED, (number, shot.index))
                self.assertFalse(shot.arc, number)
                if beat[1] != 'narrator':
                    self.assertIn(beat[1], shot.people, (number, shot.index))

    def test_foreground_motion_in_both_formats(self):
        episodes = daily.episodes()
        selected = (1, 7, 50, 100)
        with patch.multiple(cinema, landscape=lambda *args: None,
                            atmosphere=lambda *args: None, veil=lambda *args: None):
            for number in selected:
                beats = daily.parse(episodes[number])[1]
                shots = staging.plan(beats, number, series='ramayana')
                for beat, shot in zip(beats, shots, strict=True):
                    for width, height in ((720, 1280), (1280, 720)):
                        samples = []
                        for u in (.17, .51, .86):
                            surface, pen = cinema.canvas(width // 5, height // 5)
                            pen.c.scale(.2, .2)
                            cinema.stage(pen, shot, 1 + 2 * u, u, .44, beat[1], width, height)
                            samples.append(blake2b(surface.get_data(), digest_size=16).digest())
                        self.assertGreater(len(set(samples)), 1, (number, shot.index))
