import CognitiveEvolution
import Lean
import Lean.Util.CollectAxioms

open Lean Elab Command

/- Audit every declaration in the two research namespaces, including helpers.
   This command reports dependencies; it does not add axioms or prove results. -/
elab "#audit_research_axioms" : command => do
  let env ← getEnv
  let allowed : Array Name := #[`propext, `Classical.choice, `Quot.sound]
  let mut count := 0
  for (name, info) in env.constants.toList do
    if (`CognitiveEvolution).isPrefixOf name || (`CivilizationModel).isPrefixOf name then
      let axioms ← collectAxioms name
      for dependency in axioms do
        unless allowed.contains dependency do
          throwError "Disallowed axiom {dependency} in {name}"
      let kind := match info with
        | .thmInfo _ => "theorem"
        | .defnInfo _ => "definition"
        | .axiomInfo _ => "axiom"
        | _ => "auxiliary"
      let dependencyText := String.intercalate "," (axioms.toList.map toString)
      logInfo m!"AUDIT|{name}|{kind}|{dependencyText}"
      count := count + 1
  if count == 0 then
    throwError "No research declarations were audited"
  logInfo m!"AUDIT_COUNT|{count}"

#audit_research_axioms
