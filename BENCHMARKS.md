# Benchmarks

No performance claims are published yet.

The benchmark suite will compare equivalent discovery and size-calculation
workloads against npkill, fd, dust, gdu, dua-cli, and ncdu. Each run will
record tool version, kernel, filesystem, cache state, workload manifest, wall
time, time to first result, peak RSS, CPU time, and binary size.

The current implementation uses Blood std.sys.Fs.list and lstat. A low-level
getdents64 implementation will only be evaluated after a verified Blood FFI
binding exists. Results will be measured, not estimated.
