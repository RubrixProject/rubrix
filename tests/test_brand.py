"""The marks of our products."""
import subprocess
import sys
import unittest

from support import HERE, HIDDEN


class Brand(unittest.TestCase):
    def test_the_files_are_what_the_drawing_says(self):
        done = subprocess.run([sys.executable, HERE / "brand/build.py", "--check"], capture_output=True, text=True, **HIDDEN)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()
