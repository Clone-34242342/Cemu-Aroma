#!/usr/bin/env python3
"""Exercise the production acquisition control flow with a counted loader stub."""
from pathlib import Path
import os
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / 'src/Cafe/OS/libs/coreinit/coreinit_DynLoad.cpp').read_text()
start = source.index('\tuint32 OSDynLoad_AcquireInternal(')
end = source.index('\n\t\tfor (const auto& cb : notifyCallbacks)', start)
acquire = source[start:end] + '\nreturn 0;\n}\n'
preamble = r'''
#include <cassert>
#include <cstring>
#include <string_view>
using uint32 = unsigned;
using uint32be = unsigned;
using sint32 = int;
constexpr uint32 RPL_INVALID_HANDLE = 0;
unsigned references = 0, entrypoints = 0;
bool available = true;
namespace Aroma { unsigned FindModuleHandle(const char*) { return 0; } }
unsigned RPLLoader_GetHandleByModuleName(const char*) { return references && available ? 42 : 0; }
bool RPLLoader_HasDependency(const char*) { return references != 0; }
void RPLLoader_AddDependency(const char*) { ++references; }
void RPLLoader_UpdateDependencies() {}
void RPLLoader_Link() {}
void RPLLoader_CallEntrypoints() { ++entrypoints; }
enum class LogType { Force };
#define cemuLog_logDebug(...) ((void)0)
'''
checks = r'''
int main() {
    unsigned handle = 99;
    assert(OSDynLoad_AcquireInternal("nn_save.rpl", &handle, true) == 0);
    assert(handle == 0 && references == 0 && entrypoints == 0);
    assert(OSDynLoad_AcquireInternal("nn_save.rpl", &handle, false) == 0);
    assert(handle == 42 && references == 1 && entrypoints == 1);
    // The temporary Mii reader must not consume the save system's ownership.
    assert(OSDynLoad_AcquireInternal("nn_save.rpl", &handle, false) == 0);
    assert(handle == 42 && references == 2 && entrypoints == 1);
    assert(OSDynLoad_AcquireInternal("nn_save.rpl", &handle, true) == 0);
    assert(handle == 42 && references == 2 && entrypoints == 1);
    --references; // temporary reader releases its handle
    assert(references == 1 && RPLLoader_GetHandleByModuleName("nn_save.rpl") == 42);
    for (unsigned i = 0; i < 100; ++i) {
        assert(OSDynLoad_AcquireInternal("nn_save.rpl", &handle, false) == 0);
        assert(references == 2);
        --references;
        assert(references == 1);
    }
    --references;
    assert(RPLLoader_GetHandleByModuleName("nn_save.rpl") == RPL_INVALID_HANDLE);
}
'''
with tempfile.TemporaryDirectory(prefix='cemu-dynload-') as tmp:
    cpp, exe = Path(tmp) / 'test.cpp', Path(tmp) / 'test'
    cpp.write_text(preamble + acquire + checks)
    subprocess.run(shlex.split(os.environ.get('CXX', 'c++')) + ['-std=c++20', str(cpp), '-o', str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
print('PASS: first/repeated acquisition, lookup-only and temporary releases preserve module ownership')
