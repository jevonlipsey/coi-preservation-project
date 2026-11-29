"""Shared look for every paper/poster figure: Times New Roman, plain descriptive titles, one meaning per color.
Interpretation belongs in the captions, not the titles."""
import matplotlib as mpl
import matplotlib.pyplot as plt
from pathlib import Path

OUT = Path('figures')
OUT.mkdir(parents=True, exist_ok=True)

DEM = '#257de0'      # Democratic direction
REP = '#ec4647'      # Republican direction
NEUTRAL = '#9c9c9c'  # neutral ensemble
PRESSURE = '#f47230' # maps drawn under COI pressure
ENACTED = '#111111'  # enacted 2021 plan
INK = '#222222'
INK2 = '#6b6b6b'
LAYER = {'Resident submissions': '#00b894', 'Libraries & parks': '#f2a600',
         'Oil & gas': '#6a4ce2', 'Other layers': '#cfcfcf'}

# poster names (code name -> display name)
NAMES = {'superclean': 'Resident submissions', 'community': 'Submissions + libraries & parks',
         'all_maps': 'All layers combined', 'economy': 'Economic layers',
         'representable': 'Raw submissions', 'people_based': 'People-Based', 'mixed_fillers': 'Mixed Fillers',
         'government_based': 'Government-Based'}
ORDER = ['superclean', 'community', 'all_maps', 'economy']   # the four collections that actually differ


def setup():
    mpl.rcParams.update({
        'font.family': ['Times New Roman', 'STIXGeneral', 'DejaVu Sans'], 'mathtext.fontset': 'stix', 'font.size': 12, 'axes.labelsize': 12, 'axes.labelcolor': INK,
        'xtick.color': INK2, 'ytick.color': INK, 'xtick.labelsize': 11, 'ytick.labelsize': 12,
        'axes.edgecolor': '#bbbbbb', 'axes.spines.top': False, 'axes.spines.right': False,
        'legend.frameon': False, 'legend.fontsize': 11, 'figure.dpi': 110, 'savefig.dpi': 300,
        'savefig.bbox': None, 'figure.facecolor': 'white',
    })


def header(fig, title, sub=None, top=0.97, gap=0.075):
    """Centered on the whole figure. A plain description of what is plotted; no claims."""
    fig.text(0.5, top, title, ha='center', va='top', fontsize=17, color=INK)
    if sub:
        fig.text(0.5, top - gap, sub, ha='center', va='top', fontsize=12, color=INK2)


def save(fig, name):
    import figstyle as _fs
    out = _fs.OUT
    fig.savefig(out / f'{name}.png')
    fig.savefig(out / f'{name}.pdf', metadata={'CreationDate': None})   # no timestamp: re-saving an unchanged figure is a no-op in git
    plt.close(fig)
    print('saved', out / f'{name}.png')
