import sys
import os

# Add project root to path so imports work inside the container
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
