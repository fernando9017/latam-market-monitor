"""
LatAm Market Monitor - Version Information
"""

__version__ = "1.0.0"
__author__ = "ProfeGDL"
__email__ = "profe@shipyard.bot"
__description__ = "The first AI agent tool for Latin American financial markets"
__url__ = "https://github.com/profegdl/latam-market-monitor"
__shipyard_ship__ = 30
__license__ = "MIT"

def get_version_info():
    """Return version information as a dictionary"""
    return {
        "version": __version__,
        "author": __author__, 
        "description": __description__,
        "shipyard_ship": __shipyard_ship__,
        "license": __license__
    }

if __name__ == "__main__":
    info = get_version_info()
    print(f"LatAm Market Monitor v{info['version']}")
    print(f"Built by {info['author']} for Shipyard Ship #{info['shipyard_ship']}")
    print(f"{info['description']}")
    print(f"License: {info['license']}")