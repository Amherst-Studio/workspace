"""Where everything is, on any computer. Worked out from this file's own place, so no script needs a typed-in path.

The same tools live in town/ of the repository and in a working folder beside it; both have geo/ and tools/ side by side.
Settings, only needed when something is somewhere unusual (environment variables):
  AMHERST_GAME     the Unity project         (else detail-pass/ beside geo/, else Unity/ of the repository)
  AMHERST_DATA     the Amherst-Studio folder with public records and scans  (else an external drive that has it, else
                   amherst-data/ in the repository)
  AMHERST_SCRATCH  temporary files           (else geo/out/tmp/scratch)
"""
import glob, os


def _slash(p):
    return os.path.abspath(p).replace(os.sep, '/')


GEO = _slash(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
TOWN = os.path.dirname(GEO)
REPO = os.path.dirname(TOWN)
GAME = _slash(os.environ.get('AMHERST_GAME') or (TOWN + '/detail-pass' if os.path.isdir(TOWN + '/detail-pass') else REPO + '/Unity'))
ASSETS = _slash(os.environ.get('GTA_ASSETS') or GAME + '/Assets')
STREAM = ASSETS + '/StreamingAssets/Amherst'
DATA = _slash(os.environ.get('AMHERST_DATA') or next(iter(sorted(glob.glob('/Volumes/*/Amherst-Studio'))), REPO + '/amherst-data'))
RECORDS = DATA + '/Geographic-Data/Public-Records-20261223'
LIDAR = DATA + '/Geographic-Data/USGS-Lidar-20261223'
MODELS = DATA + '/Model-Sources'
SURVEY = REPO + '/.cache/alignment/Amherst_MA_Basemap_2009.lpk'      # the town's 2009 survey, 17 MB, not in Git
# The hand-made originals the records were made against; the repository itself holds the same files.
SOURCE = REPO + '/.source-versions/linden-brook-02' if os.path.isdir(REPO + '/.source-versions/linden-brook-02') else REPO
SCRATCH = _slash(os.environ.get('AMHERST_SCRATCH') or GEO + '/out/tmp/scratch')
