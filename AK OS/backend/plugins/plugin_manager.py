import importlib
import importlib.util
import os

# ==========================================
# PLUGIN FOLDER
# ==========================================

PLUGIN_FOLDER = os.path.dirname(__file__)
PLUGIN_SUFFIX = "_plugin.py"

# ==========================================
# LOAD PLUGINS
# ==========================================

def load_plugins():
    plugins = {}

    if not os.path.exists(PLUGIN_FOLDER):
        os.makedirs(PLUGIN_FOLDER)

    for file in os.listdir(PLUGIN_FOLDER):
        if not file.endswith(PLUGIN_SUFFIX):
            continue

        plugin_name = file[:-3]
        path = os.path.join(PLUGIN_FOLDER, file)

        spec = importlib.util.spec_from_file_location(plugin_name, path)
        if spec is None or spec.loader is None:
            continue

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        plugins[plugin_name] = module

    return plugins

# ==========================================
# EXECUTE PLUGIN
# ==========================================

def execute_plugin(command):
    plugins = load_plugins()

    for name, plugin in plugins.items():
        if not hasattr(plugin, "run"):
            continue

        try:
            result = plugin.run(command)
        except Exception:
            continue

        if result:
            return result

    return None

# ==========================================
# LOAD SINGLE PLUGIN
# ==========================================

def load_plugin(name):
    path = os.path.join(PLUGIN_FOLDER, f"{name}.py")
    if not os.path.isfile(path):
        raise ImportError(f"Plugin '{name}' not found")

    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load plugin '{name}'")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module