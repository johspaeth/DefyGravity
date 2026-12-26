import KaplaPhysics.Engine
import KaplaSpecs.PhysicsRules.Examples

/-! Test tool, not a proof: compares the Rattle checker with Lean's `checkPushes`.

`solve` reads builds (one per line: `k`, the number of planks, then pose x y z of each plank, in
cells of 1/k) and prints the pushes that Lean's solver proposes, as exact fractions.
`examples` prints the worked builds E1-E12 in the same form. `check` reads plans in the form
that the Rattle program `try_plans` reads, and prints `stands` or `no` for each. -/

open KaplaPhysics

def poses : List Pose := [.flatX, .flatY, .edgeX, .edgeY, .standFacingY, .standFacingX]

def cells (k : Nat) (n : Int) : Rat := (n : Rat) / (k : Rat)

partial def takeBlocks (k : Nat) : Nat → List Int → Build × List Int
  | n + 1, p :: x :: y :: z :: rest =>
    let (b, rest) := takeBlocks k n rest
    (⟨poses[p.toNat]!, cells k x, cells k y, cells k z⟩ :: b, rest)
  | _, rest => ([], rest)

partial def takePushes (k w : Nat) : Nat → List Int → List Push
  | n + 1, u :: l :: x :: y :: f :: rest =>
    ⟨u.toNat, if l == -1 then .ground else .plank l.toNat, cells k x, cells k y, cells w f⟩
      :: takePushes k w n rest
  | _, _ => []

def supportCode : Support → Int
  | .ground => -1
  | .plank j => j

def solveLine : List Int → String
  | k :: n :: rest =>
    let b := (takeBlocks k.toNat n.toNat rest).1
    match Solver.solve b with
    | .stands ps => " ".intercalate <| "stands" :: ps.map fun p =>
        s!"{p.upper},{supportCode p.lower},{p.x.num}/{p.x.den},{p.y.num}/{p.y.den},{p.force.num}/{p.force.den}"
    | .falls _ => "falls"
    | .gaveUp => "gaveup"
  | _ => "bad"

def checkLine : List Int → String
  | k :: w :: n :: rest =>
    match takeBlocks k.toNat n.toNat rest with
    | (b, m :: rest) =>
      if k > 0 && w > 0 && checkPushes b (takePushes k.toNat w.toNat m.toNat rest)
      then "stands" else "no"
    | _ => "bad"
  | _ => "bad"

def exampleLine (b : Build) : String :=
  let k := 60
  let c (q : Rat) := toString (q * k).num
  s!"{k} {b.length} " ++ " ".intercalate (b.map fun p =>
    s!"{poses.idxOf p.pose} {c p.x} {c p.y} {c p.z}")

partial def eachLine (h : IO.FS.Stream) (f : List Int → String) : IO Unit := do
  let line ← h.getLine
  unless line.isEmpty do
    IO.println (f ((line.trimAscii.toString.splitOn " ").filterMap String.toInt?))
    eachLine h f

open Examples in
def main (args : List String) : IO Unit := do
  match args with
  | ["examples"] =>
    for b in [e1, e2, e3, e4, e5, e6, e7, squareTower 3, e9, e10, e11, e12] do
      IO.println (exampleLine b)
  | ["solve"] => eachLine (← IO.getStdin) solveLine
  | ["check"] => eachLine (← IO.getStdin) checkLine
  | _ => IO.eprintln "say examples, solve or check"
