# The physics checks in Rattle

A second, separate version of part of KaplaBuilder's verified physics, written in
[Rattle](https://github.com/anthropics/rattle). Rattle is a language much like Rust in which code
is proved to meet its contract. Its proofs are written in AnTT, a proof assistant like Lean.

The Lean code does not use this folder, and this folder does not use the Lean code. CI does not
build it. Lean stays the version that the project relies on.

## What is proved

| Folder | What it holds |
|---|---|
| `physics/` | The rules of `spec/physics-rules.md` and the proofs about them, in AnTT, with exact fractions |
| `checker/` | A program that checks a plan of pushes, in Rattle, with its proof |
| `try_plans/` | A command-line program around the checker. It is proved safe, but not that it reads its input right. |
| `compare/` | A test that asks the Rattle and the Lean checker about the same plans |
| `solver/` | Links to a tactic library that comes with Rattle's source |

The main promise is the contract of `stands` in `checker/src/lib.rt`:

```
pub fn stands(k: u32, w: u32, blocks: &[Block], pushes: &[Contact]) -> bool
    ensures { result ≡ true → Stable (build_of k (blocks_of blocks.now)) }
```

If it says yes, the build is stable by rule S2. It also never panics, never overflows and always
ends. A "no" promises nothing: the plan may be wrong, or its numbers too large for 64 bits.

To review that promise, read `physics/src/Geometry.antt`, `physics/src/Rules.antt`, the
definitions at the top of `physics/src/Grid.antt`, and `checker/specs/Meaning.antt`.

`physics/src/Examples.antt` proves that E2 is stable and that E4 is not, so the rules accept a
good build and reject a bad one.

## What is ported

| Lean theorem | Here |
|---|---|
| `checkPushes_sound` | The contract of `stands`, for whole-number plans |
| `fallCertificate_sound` | `fall-certificate_sound` |
| `solidCertificate_sound` | `solid-certificate_sound` |
| `Rect.inter_contains`, `Rect.hasArea_iff` | `inter-contains`, `has-area_iff` |

That is 5 of the 33 theorems that Comparator checks. Differences from Lean:

- `stands` takes whole numbers: `k` cells to one plank thickness, `w` grains to one plank's weight.
  Lean's `checkPushes` takes any fractions.
- For falls and placement errors, the theorems are proved but there is no Rattle program yet that
  checks such a certificate.
- `restPatch` is not a function here. `RestsOver` states the same conditions directly.

Not ported: the solvers that look for pushes, the engine's answers and verdicts, building step by
step, columns, the square tower, friction, reach, turned planks, the link to `KaplaCore`, and all
of `semantics/` and `core/`.

## Building it

Rattle builds only on x86-64 Linux, and the first build of its toolchain takes over two hours on
16 cores. It is a research preview.

1. Get Rattle at commit `3237c1496bb7566637d2bacf51c67d8c984d4e56` and build it as its README says.
2. In this folder, link to that checkout:

```bash
ln -s /path/to/rattle toolchain
```

3. Build. A build fails unless every proof is accepted.

```bash
bazel build //checker //physics //try_plans
```

`bazel run //checker:checker.dev` is a quick check while you edit. It gives no verdict.

## Comparing with Lean

From the repository's root, after `lake build KaplaPhysics.Engine KaplaSpecs.PhysicsRules.Examples`:

```bash
python3 rattle/compare/plans.py builds 1 400 > builds
```

```bash
lake env lean --run rattle/compare/Plans.lean solve < builds > answers
```

```bash
python3 rattle/compare/plans.py plans 2 builds answers > plans
```

```bash
lake env lean --run rattle/compare/Plans.lean check < plans > lean.out
```

Then run `try_plans < plans > rattle.out` where Rattle is built, and compare the two outputs.
They should be equal unless a number is too large for the Rattle program, which then says `no`.

On 2026-12-26 the two agreed on all 32,060 plans tried: 5,667 that stand and 26,393 that do not.
They came from E1-E12 and 6,400 random builds: the Lean solver's own plan, and copies with one
number changed.

## What is trusted

- AnTT's kernel, with its built-in natural number arithmetic
- Rattle's compiler and its model of the language, as its own threat model describes
- The definitions listed above for review, which were translated from Lean by hand
- For `try_plans`, the code that reads the input

No axioms are used in `physics/`.
