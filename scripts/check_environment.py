"""Inspect the active Python environment and run CPU or CUDA smoke checks."""
import argparse
import ctypes
import gc
from pathlib import Path
import platform
import sys

import numpy
import pandas
import pytest
import scipy
import torch


def check_tensor(value):
    if value is None or not torch.isfinite(value).all():
        raise ValueError("Missing or non-finite tensor")


def matmul(device, dtype):
    x = torch.ones(16, 16, device=device, dtype=dtype, requires_grad=True)
    y = x @ x
    torch.testing.assert_close(y, torch.full_like(x, 16), atol=0, rtol=0)
    y.sum().backward()
    torch.testing.assert_close(x.grad, torch.full_like(x, 32), atol=0, rtol=0)
    print("PASS", device, dtype, "matmul + backward")


def models(cuda):
    experiments = Path(__file__).resolve().parents[1] / "experiments"
    sys.path[:0] = [str(experiments / name) for name in ("03-memory", "04-gru-control")]
    from review import GRU, Gated, registers

    torch.manual_seed(901)
    x, _ = registers(8, 10, 20901)
    for model in (Gated(16, 16, 4, 1, 901), GRU()):
        with torch.no_grad():
            reference = model(x)
        check_tensor(reference)
        if cuda:
            model, inputs = model.cuda(), x.cuda()
        else:
            inputs = x
        output = model(inputs)
        output.square().mean().backward()
        for param in model.parameters():
            check_tensor(param.grad)
        result = output.detach().cpu()
        torch.testing.assert_close(result, reference, rtol=0, atol=1e-5)
        print("PASS", type(model).__name__, output.device, "FP32 forward + backward",
              "max_abs_diff", (result - reference).abs().max().item())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cuda", action="store_true", help="require CUDA execution")
    cuda = parser.parse_args().cuda
    print(platform.system(), platform.version(), "Python", platform.python_version())
    for lib in (torch, numpy, pandas, scipy, pytest):
        print(lib.__name__, lib.__version__)
    print("torch.version.cuda", torch.version.cuda, "available", torch.cuda.is_available())
    if not cuda:
        matmul("cpu", torch.float32)
        models(False)
        return
    if not torch.cuda.is_available():
        sys.exit("BLOCKED: CUDA unavailable")
    if sys.platform == "win32":
        dll = next((Path(torch.__file__).parent / "lib").glob("cudart64_*.dll"))
        version = ctypes.c_int()
        if ctypes.WinDLL(str(dll)).cudaRuntimeGetVersion(ctypes.byref(version)) != 0:
            sys.exit("FAIL: cudaRuntimeGetVersion")
        print("CUDA runtime", version.value)
    print(torch.cuda.get_device_name(), "capability", torch.cuda.get_device_capability())
    before = torch.cuda.memory_allocated()
    probe = torch.empty(1024, 1024, device="cuda", dtype=torch.float32)
    allocated = torch.cuda.memory_allocated()
    del probe
    torch.cuda.synchronize()
    released = torch.cuda.memory_allocated()
    if allocated <= before or released != before:
        sys.exit("FAIL: CUDA allocation or release")
    print("PASS CUDA allocated bytes before/during/after", before, allocated, released)
    torch.backends.cudnn.rnn.fp32_precision = "ieee"
    print("cuDNN RNN fp32_precision", torch.backends.cudnn.rnn.fp32_precision)
    matmul("cuda", torch.float32)
    if torch.cuda.is_bf16_supported(including_emulation=False):
        matmul("cuda", torch.bfloat16)
    else:
        print("SKIPPED: native BF16 unavailable")
    models(True)
    gc.collect()
    torch.cuda.synchronize()
    torch.cuda.empty_cache()
    print("CUDA final allocated bytes", torch.cuda.memory_allocated())


if __name__ == "__main__":
    main()
