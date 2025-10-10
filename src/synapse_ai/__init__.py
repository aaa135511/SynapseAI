"""SynapseAI Package"""
from importlib import metadata

try:
    __version__ = metadata.version("synapse_ai")
except metadata.PackageNotFoundError:
    __version__ = "unknown"
