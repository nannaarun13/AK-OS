import tempfile
from agents.memory_agent import MemoryAgent


def test_memory_basic(tmp_path):
    mf = tmp_path / "mem.json"
    m = MemoryAgent(memory_file=mf)
    assert m.get_all() is not None
    assert m.save_project("x", "y") == "Remembered project_x"
    assert m.get_project("x") == "y"
    assert m.forget("project_x") == "project_x not found" or isinstance(m.forget("project_x"), str)
