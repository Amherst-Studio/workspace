from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from terrain_drives import approaches


class TerrainDrivesTest(unittest.TestCase):
    def test_rejects_missing_direction_with_all_cells_present(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root/'routes.bin').write_text('{"roads": []}')
            crossings = root/'crossings.csv'
            names = [f'c{i}E' for i in range(1,1081)]
            names.extend(f'c{i}S' for i in range(1,223))
            with patch('terrain_drives.sites', side_effect=RuntimeError('Reached route validation')):
                for rows in (names, names + [names[0]]):
                    with self.subTest(row_count=len(rows)):
                        crossings.write_text('name\n' + '\n'.join(rows) + '\n')
                        with self.assertRaisesRegex(ValueError, 'Expected 1303 distinct crossing rows'):
                            list(approaches(root, crossings))


if __name__ == '__main__':
    unittest.main()
