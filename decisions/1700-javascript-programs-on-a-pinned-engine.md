# 1700. Programs are JavaScript on a pinned engine build

## Status

proposed

## Context

Rules cover most missions. What rules cannot say needs a small, deterministic, interruptible language that models write well, on macOS and Linux, and later Windows. The owner approved "code is a pure step in a confined worker".

## Decision

A program is JavaScript on QuickJS-NG, run in a hardened context with a prelude that removes every global that reads time, randomness, locale, the host, or the process. The engine build is part of the language id a definition names, and a change to the prelude is a new language id. Everything a program can reach from its globals and syntax equals a reviewed snapshot, and a test fails when an engine change alters it.

## Alternatives

- Luau: more new C++ code, iteration order that varied between runs, arrays and objects sharing one type, and longer programs.
- A purpose-built code-mode language: promising, but too young and too large for now; the contract is engine-neutral JSON, so a later switch is a new language id.
- WebAssembly components: a compile step a self-change cannot easily take, or a JavaScript engine inside WebAssembly at several times the cost.
- A Lisp: more tokens and more bracket errors from models.
- A Python subset: breaks models' expectations at the edges, and known subsets leak.

## Consequences

- Engine upgrades ship as a new language id and reach each mission by replay.
