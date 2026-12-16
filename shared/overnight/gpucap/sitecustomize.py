# Loaded by every Python a job started with shared/overnight/launch runs (launch puts this folder on PYTHONPATH).
# If GPU_CAP_GB is set, PyTorch in that process may use at most that much graphics-card memory: going over raises
# an out-of-memory error in this job only, never in another job on the card.
import os, sys
_cap = os.environ.get("GPU_CAP_GB")
if _cap:
    import importlib.abc, importlib.util

    class _CapTorch(importlib.abc.MetaPathFinder):
        def find_spec(self, name, path, target=None):
            if name != "torch":
                return None
            sys.meta_path.remove(self)
            spec = importlib.util.find_spec("torch")
            if spec is None or spec.loader is None:
                return spec
            run = spec.loader.exec_module

            def exec_module(module):
                run(module)
                try:
                    if module.cuda.is_available():
                        total = module.cuda.get_device_properties(0).total_memory
                        frac = min(1.0, float(_cap) * 2**30 / total)
                        for d in range(module.cuda.device_count()):
                            module.cuda.set_per_process_memory_fraction(frac, d)
                        print(f"[gpucap] PyTorch capped at {_cap} GB of GPU memory", file=sys.stderr)
                except Exception as e:  # never stop a job over this
                    print(f"[gpucap] cap not set: {e}", file=sys.stderr)

            spec.loader.exec_module = exec_module
            return spec

    sys.meta_path.insert(0, _CapTorch())
