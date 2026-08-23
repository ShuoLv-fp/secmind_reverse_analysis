# Enhanced reverse analysis: reverse_demo.exe

- Status: `completed`
- SHA256: `efb6050e10a8d548ae454034120a233283b33d5d679e6fc06147549441f82c38`
- Format: `PE`
- Architecture: `x86-64`
- Machine: `AMD64`
- Subsystem: `WINDOWS_CUI`
- Image base: `0x140000000`
- Entrypoint RVA: `0x14e0`
- Entrypoint VA: `0x1400014e0`

## What improved

- PE header parsing: architecture, subsystem, image base, entry point.
- Section inspection: names, sizes, entropy, and flags.
- Import table parsing: real API names are collected instead of only raw strings.
- Heuristic string recovery: XOR-based scan surfaces hidden candidates such as tokens and domains.

## Likely behavior from imports
- `GetLastError` -> error handling
- `SetUnhandledExceptionFilter` -> exception handling
- `Sleep` -> delay / pacing
- `VirtualProtect` -> memory protection change
- `VirtualQuery` -> memory query
- `fclose` -> file close
- `fopen` -> file open / file I/O
- `fprintf` -> formatted file output
- `fputc` -> character output
- `fwrite` -> binary or file output
- `memcpy` -> memory copy
- `memset` -> memory initialization
- `puts` -> console output
- `strcmp` -> string comparison
- `strlen` -> string length
- `strncmp` -> bounded string comparison

## Recovered strings

- `xn.onnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn` from `.CRT` with XOR `0x6e`
- `n.onnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn` from `.data` with XOR `0x6e`
- `1aaf0aaf0aaf0aaf0aaf0aaf0aaf0aaf0aat.aaf` from `.rdata` with XOR `0x9e`
- `n.onnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn` from `.rdata` with XOR `0x6e`
- `444444441444-444I44444444444444444444444444444` from `.rdata` with XOR `0x34`
- `PPPPPPPPUPPPIPPP-PPPPPPPPPPPPPPPPPPPPPPPPPPPPP` from `.rdata` with XOR `0x50`
- `xn.onnnnnnnnnnnnnnnnnnnnnnnnnnnn` from `.rdata` with XOR `0x6e`
- `n.onnn.xn.onnnnnnnnnnnnnnnnnnn` from `.CRT` with XOR `0x6e`
- `n.onnnnnnnnnnnnnn.onnnnnnnnnnn` from `.rdata` with XOR `0x6e`
- `ZZZZZZZZSECMIND-REVERSE-OKZZZZZZZZZZZZZZ` from `.rdata` with XOR `0x5a`
- `llmlllmlllmlllmhmlh.llmjolj` from `.xdata` with XOR `0x6c`
- `xllmhmlh.llmlllmlllmhmlh` from `.xdata` with XOR `0x6c`
- `n.onnnnnnnnnnnnnnnnnnn` from `.CRT` with XOR `0x6e`
- `azkmz.hogbkj.ygzf.majk` from `.rdata` with XOR `0x0e`
- `mlllmhmlh.llmhmlh` from `.xdata` with XOR `0x6c`
- `nnnnnnnnnnnn.nnn` from `.data` with XOR `0x6e`
- `n.onnnnnnnnnnnn` from `.rdata` with XOR `0x6e`
- `n.onnnnnnnnnnnv` from `.rdata` with XOR `0x6e`
- `sn.onnnnnnnnnnn` from `.rdata` with XOR `0x6e`
- `yn.onnnnnnnnnnn` from `.rdata` with XOR `0x6e`

## Limitations

- No dynamic execution was performed.
- No full disassembly engine is bundled in this helper.
- XOR decoding is heuristic and may include false positives.
