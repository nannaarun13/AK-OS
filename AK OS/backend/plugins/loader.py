import os
import importlib


class PluginLoader:

    def __init__(self):

        self.plugins = {}

    def load_plugins(self):

        for file in os.listdir("plugins"):

            if file.endswith("_plugin.py"):

                module_name = file[:-3]

                module = importlib.import_module(

                    f"plugins.{module_name}"
                )

                self.plugins[module_name] = module

        return self.plugins